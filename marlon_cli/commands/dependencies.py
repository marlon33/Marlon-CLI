from __future__ import annotations

import argparse
import csv
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from rich.console import Console
from rich.table import Table

from marlon_cli.utils import human_bytes

console = Console()
TARGET_NAMES = {"node_modules", "vendor"}


@dataclass(frozen=True)
class FoundDirectory:
    path: Path
    kind: str
    size_bytes: int
    file_count: int


def register(subparsers) -> None:
    from marlon_cli.help import command_parser

    parser = command_parser(
        subparsers,
        "dependencies",
        aliases=["deps"],
        help_text="Localiza pastas node_modules e vendor.",
        description="Analisa projetos, calcula o tamanho das dependências e pode gerar um relatório CSV.",
        examples=(
            "  marlon dependencies\n"
            "  marlon deps ~/Projetos\n"
            "  marlon dependencies ~/Projetos --csv ~/relatorio.csv"
        ),
    )
    parser.add_argument(
        "directory",
        type=Path,
        nargs="?",
        default=Path.cwd(),
        help="Diretório base (padrão: diretório atual).",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        help="Salva o resultado em um relatório CSV.",
    )
    parser.set_defaults(handler=run)


def directory_stats(directory: Path) -> tuple[int, int]:
    total_size = 0
    file_count = 0

    for root, _dirs, files in os.walk(directory, followlinks=False):
        root_path = Path(root)
        for filename in files:
            file_path = root_path / filename
            try:
                if file_path.is_symlink():
                    continue
                total_size += file_path.stat().st_size
                file_count += 1
            except (FileNotFoundError, PermissionError, OSError):
                continue

    return total_size, file_count


def find_target_directories(base_dir: Path) -> Iterable[Path]:
    for root, dirs, _files in os.walk(base_dir, topdown=True, followlinks=False):
        root_path = Path(root)
        matched = [name for name in dirs if name in TARGET_NAMES]

        for name in matched:
            yield root_path / name

        dirs[:] = [name for name in dirs if name not in TARGET_NAMES]


def scan(base_dir: Path) -> list[FoundDirectory]:
    results: list[FoundDirectory] = []

    for directory in find_target_directories(base_dir):
        console.print(f"[dim]Analisando:[/dim] {directory}")
        size_bytes, file_count = directory_stats(directory)
        results.append(
            FoundDirectory(
                path=directory,
                kind=directory.name,
                size_bytes=size_bytes,
                file_count=file_count,
            )
        )

    return sorted(results, key=lambda item: item.size_bytes, reverse=True)


def save_csv(results: list[FoundDirectory], output_file: Path) -> None:
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with output_file.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["tipo", "caminho", "tamanho_bytes", "tamanho_formatado", "arquivos"])
        for item in results:
            writer.writerow(
                [item.kind, str(item.path), item.size_bytes, human_bytes(item.size_bytes), item.file_count]
            )


def run(args: argparse.Namespace) -> None:
    base_dir = args.directory.expanduser().resolve()

    if not base_dir.exists():
        console.print(f"[red]Diretório não encontrado:[/red] {base_dir}")
        return
    if not base_dir.is_dir():
        console.print(f"[red]O caminho não é um diretório:[/red] {base_dir}")
        return

    console.print(f"[bold]Procurando dependências em:[/bold] {base_dir}")
    results = scan(base_dir)

    if not results:
        console.print("\n[yellow]Nenhuma pasta node_modules ou vendor foi encontrada.[/yellow]")
        return

    table = Table(title="📦 Dependências encontradas")
    table.add_column("Tipo", style="cyan")
    table.add_column("Tamanho", justify="right")
    table.add_column("Arquivos", justify="right")
    table.add_column("Caminho")

    for item in results:
        table.add_row(item.kind, human_bytes(item.size_bytes), str(item.file_count), str(item.path))

    console.print(table)
    console.print(f"[bold]Pastas:[/bold] {len(results)}")
    console.print(f"[bold]Arquivos:[/bold] {sum(item.file_count for item in results)}")
    console.print(
        f"[bold]Espaço total:[/bold] {human_bytes(sum(item.size_bytes for item in results))}"
    )

    if args.csv:
        output_file = args.csv.expanduser().resolve()
        save_csv(results, output_file)
        console.print(f"\n[green]Relatório salvo em:[/green] {output_file}")
