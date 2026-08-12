from __future__ import annotations

import argparse
import os

from rich.console import Console

from marlon_cli.commands import dependencies, dev, disks, docker, downloads, ports, status
from marlon_cli.help import HelpFormatter

console = Console()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=os.getenv("MARLON_CLI_COMMAND_NAME", "marlon"),
        description=(
            "Marlon CLI — métricas do sistema e automações úteis para Linux.\n\n"
            "Execute um comando com --help para ver opções e exemplos específicos."
        ),
        epilog=(
            "Exemplos:\n"
            "  marlon\n"
            "  marlon status\n"
            "  marlon docker --help\n"
            "  marlon downloads --dry-run\n"
            "  marlon dependencies ~/Projetos --csv relatorio.csv\n\n"
            "Ajuda por comando:\n"
            "  marlon <comando> --help"
        ),
        formatter_class=HelpFormatter,
    )
    parser.add_argument("--version", action="version", version="marlon 0.3.0")

    subparsers = parser.add_subparsers(dest="command", title="comandos", metavar="COMANDO")
    status.register(subparsers)
    disks.register(subparsers)
    docker.register(subparsers)
    dev.register(subparsers)
    ports.register(subparsers)
    downloads.register(subparsers)
    dependencies.register(subparsers)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if not getattr(args, "command", None):
        status.run(args)
        return

    handler = getattr(args, "handler", None)
    if handler is None:
        parser.print_help()
        return

    try:
        handler(args)
    except KeyboardInterrupt:
        console.print("\n[yellow]Operação cancelada.[/yellow]")
