from __future__ import annotations

import json
from pathlib import Path

import psutil
from rich.console import Console
from rich.table import Table

from marlon_cli.utils import command_exists, human_bytes, run_command

console = Console()


def register(subparsers) -> None:
    from marlon_cli.help import command_parser

    parser = command_parser(
        subparsers,
        "disks",
        help_text="Exibe discos físicos e partições.",
        description="Lista discos, partições, sistemas de arquivos, pontos de montagem e uso.",
        examples="  marlon disks",
    )
    parser.set_defaults(handler=run)


def get_disks() -> list[dict]:
    if not command_exists("lsblk"):
        return []

    code, stdout, stderr = run_command(
        [
            "lsblk",
            "--json",
            "--bytes",
            "--output",
            "NAME,PATH,TYPE,SIZE,FSTYPE,MOUNTPOINT,MODEL",
        ],
        timeout=10,
    )

    if code != 0:
        console.print(f"[red]Erro ao executar lsblk:[/red] {stderr}")
        return []

    try:
        data = json.loads(stdout)
    except json.JSONDecodeError:
        console.print("[red]Não foi possível interpretar a saída do lsblk.[/red]")
        return []

    return [
        device
        for device in data.get("blockdevices", [])
        if device.get("type") == "disk"
    ]


def get_partition_usage(mountpoint: str | None) -> tuple[str, str, str]:
    if not mountpoint:
        return "-", "-", "-"

    try:
        usage = psutil.disk_usage(mountpoint)
    except (PermissionError, FileNotFoundError, OSError):
        return "-", "-", "-"

    return (
        human_bytes(usage.used),
        human_bytes(usage.free),
        f"{usage.percent:.1f}%",
    )


def add_partition_rows(
    table: Table,
    disk_name: str,
    partitions: list[dict],
) -> None:
    for partition in partitions:
        mountpoint = partition.get("mountpoint")
        used, free, percent = get_partition_usage(mountpoint)

        table.add_row(
            disk_name,
            partition.get("name") or "-",
            partition.get("fstype") or "-",
            mountpoint or "[dim]Não montada[/dim]",
            human_bytes(partition.get("size") or 0),
            used,
            free,
            percent,
        )

        children = partition.get("children") or []

        if children:
            add_partition_rows(table, disk_name, children)


def run(_args) -> None:
    disks = get_disks()

    if not disks:
        console.print("[yellow]Nenhum disco físico encontrado.[/yellow]")
        return

    table = Table(title="💾 Discos físicos e partições")

    table.add_column("Disco", style="bold cyan")
    table.add_column("Partição")
    table.add_column("Sistema")
    table.add_column("Montagem")
    table.add_column("Total", justify="right")
    table.add_column("Usado", justify="right")
    table.add_column("Livre", justify="right")
    table.add_column("Uso", justify="right")

    total_physical_size = 0

    for disk in disks:
        disk_name = disk.get("name") or "-"
        disk_model = (disk.get("model") or "Modelo desconhecido").strip()
        disk_size = disk.get("size") or 0

        total_physical_size += disk_size

        table.add_section()

        table.add_row(
            f"{disk_name}\n{disk_model}",
            "[bold]Disco físico[/bold]",
            "-",
            "-",
            human_bytes(disk_size),
            "-",
            "-",
            "-",
        )

        children = disk.get("children") or []

        if children:
            add_partition_rows(table, disk_name, children)
        else:
            table.add_row(
                disk_name,
                "-",
                "-",
                "[dim]Sem partições[/dim]",
                human_bytes(disk_size),
                "-",
                "-",
                "-",
            )

    console.print(table)

    console.print(
        f"\n[bold cyan]Capacidade física total:[/bold cyan] "
        f"{human_bytes(total_physical_size)}"
    )