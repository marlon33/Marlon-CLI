from __future__ import annotations

from rich.console import Console
from rich.table import Table

from marlon_cli.utils import command_exists, run_command

console = Console()

TOOLS = {
    "PHP": ["php", "--version"],
    "Composer": ["composer", "--version"],
    "Node.js": ["node", "--version"],
    "npm": ["npm", "--version"],
    "Python": ["python3", "--version"],
    "Git": ["git", "--version"],
    "Docker": ["docker", "--version"],
}


def register(subparsers) -> None:
    from marlon_cli.help import command_parser

    parser = command_parser(
        subparsers,
        "dev",
        help_text="Exibe ferramentas de desenvolvimento instaladas.",
        description="Consulta versões de PHP, Composer, Node.js, npm, Python, Git e Docker.",
        examples="  marlon dev",
    )
    parser.set_defaults(handler=run)


def run(_args) -> None:
    table = Table(title="🧰 Ambiente de desenvolvimento")
    table.add_column("Ferramenta", style="cyan")
    table.add_column("Versão / estado")

    for name, command in TOOLS.items():
        executable = command[0]

        if not command_exists(executable):
            table.add_row(name, "[dim]Não instalado[/dim]")
            continue

        code, stdout, stderr = run_command(command, timeout=5)
        output = stdout or stderr
        first_line = output.splitlines()[0] if output else "Disponível"
        table.add_row(name, first_line if code == 0 else f"[red]{first_line}[/red]")

    console.print(table)
