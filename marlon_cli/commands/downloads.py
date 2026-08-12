from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from typing import Final

from rich.console import Console

console = Console()

CATEGORIES: Final[dict[str, set[str]]] = {
    "Imagens": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".tiff", ".ico"},
    "Documentos": {".pdf", ".doc", ".docx", ".odt", ".txt", ".rtf", ".md", ".epub"},
    "Planilhas": {".xls", ".xlsx", ".ods", ".csv"},
    "Apresentacoes": {".ppt", ".pptx", ".odp"},
    "Compactados": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".tgz"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm", ".m4v"},
    "Audios": {".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac", ".wma"},
    "Instaladores": {".deb", ".rpm", ".appimage", ".flatpakref", ".snap", ".exe", ".msi"},
    "Codigos": {
        ".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".php", ".html", ".css",
        ".scss", ".json", ".xml", ".yaml", ".yml", ".sh", ".sql", ".c", ".cpp",
        ".h", ".hpp", ".go", ".rs",
    },
    "Fontes": {".ttf", ".otf", ".woff", ".woff2"},
    "Torrents": {".torrent"},
}


def register(subparsers) -> None:
    from marlon_cli.help import command_parser

    parser = command_parser(
        subparsers,
        "downloads",
        help_text="Organiza arquivos de uma pasta por tipo.",
        description="Move arquivos para categorias como Imagens, Documentos, Vídeos e Compactados.",
        examples=(
            "  marlon downloads --dry-run\n"
            "  marlon downloads\n"
            '  marlon downloads --folder "~/Área de Trabalho"'
        ),
    )
    parser.add_argument(
        "--folder",
        type=Path,
        default=Path.home() / "Downloads",
        help="Pasta que será organizada (padrão: ~/Downloads).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostra as alterações sem mover arquivos.",
    )
    parser.set_defaults(handler=run)


def category_for(file_path: Path) -> str:
    extension = file_path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "Outros"


def unique_destination(destination: Path) -> Path:
    if not destination.exists():
        return destination

    counter = 1
    while True:
        candidate = destination.with_name(
            f"{destination.stem}_{counter}{destination.suffix}"
        )
        if not candidate.exists():
            return candidate
        counter += 1


def run(args: argparse.Namespace) -> None:
    folder = args.folder.expanduser().resolve()

    if not folder.exists():
        console.print(f"[red]Pasta não encontrada:[/red] {folder}")
        return
    if not folder.is_dir():
        console.print(f"[red]O caminho não é uma pasta:[/red] {folder}")
        return

    moved = 0
    skipped = 0
    console.print(f"[bold]Organizando:[/bold] {folder}")

    for item in folder.iterdir():
        if not item.is_file() or item.name.startswith("."):
            skipped += 1
            continue

        category = category_for(item)
        target_dir = folder / category
        target_file = unique_destination(target_dir / item.name)

        if args.dry_run:
            console.print(
                f"[yellow]SIMULAÇÃO[/yellow] {item.name} → {category}/{target_file.name}"
            )
        else:
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(item), str(target_file))
            console.print(f"[green]Movido[/green] {item.name} → {category}/{target_file.name}")

        moved += 1

    action = "seriam movidos" if args.dry_run else "movidos"
    console.print(
        f"\n[bold green]Concluído:[/bold green] {moved} arquivo(s) {action}; "
        f"{skipped} item(ns) ignorado(s)."
    )
