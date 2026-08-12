from __future__ import annotations

from rich.console import Console
from rich.table import Table

from marlon_cli.utils import command_exists, run_command

console = Console()


def register(subparsers) -> None:
    from marlon_cli.help import command_parser

    parser = command_parser(
        subparsers,
        "ports",
        help_text="Lista portas TCP em escuta.",
        description="Mostra portas TCP abertas localmente e os processos associados quando disponíveis.",
        examples="  marlon ports\n  sudo marlon ports",
    )
    parser.set_defaults(handler=run)


def run(_args) -> None:
    if command_exists("ss"):
        command = ["ss", "-ltnp"]
    elif command_exists("netstat"):
        command = ["netstat", "-ltnp"]
    else:
        console.print("[red]Nem ss nem netstat estão disponíveis.[/red]")
        return

    code, stdout, stderr = run_command(command, timeout=10)
    if code != 0:
        console.print(f"[red]Erro ao consultar portas:[/red] {stderr}")
        return

    table = Table(title="🌐 Portas TCP em escuta")
    table.add_column("Endereço")
    table.add_column("Processo / informação")

    lines = stdout.splitlines()
    for line in lines[1:]:
        columns = line.split()
        if len(columns) < 4:
            continue

        address = columns[3] if command[0] == "ss" else columns[3]
        process = " ".join(columns[5:]) if len(columns) > 5 else "-"
        table.add_row(address, process)

    console.print(table)
