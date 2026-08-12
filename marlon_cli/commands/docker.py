from __future__ import annotations

from rich.console import Console
from rich.prompt import Confirm
from rich.table import Table

from marlon_cli.help import command_parser
from marlon_cli.utils import command_exists, run_command


console = Console()


def register(subparsers) -> None:
    parser = command_parser(
        subparsers,
        "docker",
        help_text="Exibe informações e executa operações do Docker.",
        description=(
            "Lista containers e oferece comandos para parar, limpar "
            "ou remover recursos do Docker."
        ),
        examples=(
            "  marlon docker\n"
            "  marlon docker stop\n"
            "  marlon docker clean\n"
            "  marlon docker nuke\n"
            "  marlon docker nuke --yes"
        ),
    )

    docker_subparsers = parser.add_subparsers(
        dest="docker_command",
        title="ações",
        metavar="AÇÃO",
    )

    stop_parser = command_parser(
        docker_subparsers,
        "stop",
        help_text="Para todos os containers Docker em execução.",
        description=(
            "Para todos os containers Docker em execução e remove "
            "redes personalizadas que não estão mais sendo utilizadas."
        ),
        examples="  marlon docker stop",
    )
    stop_parser.set_defaults(handler=stop)

    clean_parser = command_parser(
        docker_subparsers,
        "clean",
        help_text="Remove recursos Docker não utilizados.",
        description="Executa uma limpeza dos recursos Docker que não estão em uso.",
        examples="  marlon docker clean",
    )
    clean_parser.set_defaults(handler=clean)

    nuke_parser = command_parser(
        docker_subparsers,
        "nuke",
        help_text="Remove todos os dados locais do Docker.",
        description=(
            "Remove containers, imagens, volumes e redes. "
            "Esta ação é destrutiva."
        ),
        examples="  marlon docker nuke\n  marlon docker nuke --yes",
    )

    nuke_parser.add_argument(
        "--yes",
        action="store_true",
        help="Executa sem solicitar confirmação.",
    )

    nuke_parser.set_defaults(handler=nuke)

    parser.set_defaults(handler=run)


def ensure_docker() -> bool:
    if not command_exists("docker"):
        console.print("[red]Docker não está instalado.[/red]")
        return False

    code, _, stderr = run_command(["docker", "info"], timeout=10)

    if code != 0:
        console.print(
            "[red]Não foi possível acessar o Docker.[/red]\n"
            f"{stderr or 'Verifique se o serviço está rodando.'}"
        )
        return False

    return True


def execute_step(
    title: str,
    command: list[str],
    *,
    ignore_empty_error: bool = False,
) -> bool:
    console.print(f"[cyan]→[/cyan] {title}...")

    code, stdout, stderr = run_command(command, timeout=300)

    if code == 0:
        console.print(f"[green]✔[/green] {title}")

        if stdout:
            console.print(f"[dim]{stdout}[/dim]")

        return True

    if ignore_empty_error and not stdout:
        console.print(f"[green]✔[/green] {title}")
        return True

    console.print(f"[red]✘ {title}[/red]")

    if stderr:
        console.print(f"[dim]{stderr}[/dim]")

    return False


def run(_args) -> None:
    if not ensure_docker():
        return

    code, stdout, stderr = run_command(
        [
            "docker",
            "ps",
            "-a",
            "--format",
            "{{.Names}}|{{.Image}}|{{.Status}}|{{.Ports}}",
        ],
        timeout=20,
    )

    if code != 0:
        console.print(f"[red]Erro ao consultar Docker:[/red] {stderr}")
        return

    table = Table(title="🐳 Containers Docker")
    table.add_column("Nome", style="cyan")
    table.add_column("Imagem")
    table.add_column("Status")
    table.add_column("Portas")

    if not stdout:
        table.add_row("-", "-", "Nenhum container", "-")
    else:
        for line in stdout.splitlines():
            parts = (line.split("|", 3) + ["", "", "", ""])[:4]
            table.add_row(*parts)

    console.print(table)

    show_disk_usage()


def stop(_args) -> None:
    """
    Equivalente global ao `docker compose down`.

    Para e remove todos os containers Docker e remove redes
    personalizadas não utilizadas.

    Imagens e volumes são preservados.
    """
    if not ensure_docker():
        return

    console.print(
        "\n[bold yellow]Docker Stop[/bold yellow]\n"
        "Todos os containers serão parados e removidos.\n"
        "Redes personalizadas não utilizadas serão removidas.\n"
        "Imagens e volumes serão preservados.\n"
    )

    success = True

    container_ids = get_ids(
        ["docker", "ps", "--all", "--quiet"]
    )

    if container_ids:
        if not execute_step(
            f"Parando e removendo {len(container_ids)} container(s)",
            ["docker", "rm", "--force", *container_ids],
        ):
            success = False
    else:
        console.print(
            "[green]✔[/green] Nenhum container encontrado"
        )

    if not execute_step(
        "Removendo redes Docker não utilizadas",
        ["docker", "network", "prune", "--force"],
    ):
        success = False

    console.print()

    if success:
        console.print(
            "[bold green]"
            "Ambiente Docker desmontado com sucesso."
            "[/bold green]\n"
            "[dim]Imagens e volumes foram preservados.[/dim]"
        )
    else:
        console.print(
            "[bold yellow]"
            "A operação terminou, mas algumas etapas falharam."
            "[/bold yellow]"
        )

    show_disk_usage()

def clean(_args) -> None:
    """
    Remove apenas recursos que não estão sendo utilizados.

    Containers em execução e volumes ligados a containers existentes
    não são removidos.
    """
    if not ensure_docker():
        return

    console.print(
        "\n[bold yellow]Docker Clean[/bold yellow]\n"
        "Serão removidos containers parados, imagens não utilizadas,\n"
        "volumes não utilizados, redes não utilizadas e cache de build.\n"
    )

    steps = [
        (
            "Removendo containers parados",
            ["docker", "container", "prune", "--force"],
        ),
        (
            "Removendo imagens não utilizadas",
            ["docker", "image", "prune", "--all", "--force"],
        ),
        (
            "Removendo volumes não utilizados",
            ["docker", "volume", "prune", "--all", "--force"],
        ),
        (
            "Removendo redes não utilizadas",
            ["docker", "network", "prune", "--force"],
        ),
        (
            "Removendo cache de build",
            ["docker", "builder", "prune", "--all", "--force"],
        ),
    ]

    success = True

    for title, command in steps:
        if not execute_step(title, command):
            success = False

    console.print()

    if success:
        console.print(
            "[bold green]Docker limpo com sucesso.[/bold green]"
        )
    else:
        console.print(
            "[bold yellow]"
            "A limpeza terminou, mas algumas etapas falharam."
            "[/bold yellow]"
        )

    show_disk_usage()


def nuke(args) -> None:
    """
    Remove todos os containers, imagens, volumes, redes personalizadas
    e caches do Docker.
    """
    if not ensure_docker():
        return

    console.print(
        "\n[bold red]ATENÇÃO: RESET TOTAL DO DOCKER[/bold red]\n\n"
        "Este comando apagará permanentemente:\n"
        "• todos os containers, inclusive os que estão rodando;\n"
        "• todas as imagens;\n"
        "• todos os volumes e bancos de dados;\n"
        "• todas as redes personalizadas;\n"
        "• todo o cache de build.\n"
    )

    if not args.yes:
        confirmed = Confirm.ask(
            "[bold red]Deseja realmente apagar tudo do Docker?[/bold red]",
            default=False,
        )

        if not confirmed:
            console.print("[yellow]Operação cancelada.[/yellow]")
            return

        second_confirmation = Confirm.ask(
            "[bold red]"
            "Tem certeza? Os volumes não poderão ser recuperados."
            "[/bold red]",
            default=False,
        )

        if not second_confirmation:
            console.print("[yellow]Operação cancelada.[/yellow]")
            return

    success = True

    container_ids = get_ids(
        ["docker", "ps", "--all", "--quiet"]
    )

    if container_ids:
        if not execute_step(
            "Parando e removendo todos os containers",
            ["docker", "rm", "--force", *container_ids],
        ):
            success = False
    else:
        console.print(
            "[green]✔[/green] Nenhum container encontrado"
        )

    image_ids = get_ids(
        ["docker", "image", "ls", "--all", "--quiet"]
    )

    if image_ids:
        image_ids = list(dict.fromkeys(image_ids))

        if not execute_step(
            "Removendo todas as imagens",
            ["docker", "image", "rm", "--force", *image_ids],
        ):
            success = False
    else:
        console.print(
            "[green]✔[/green] Nenhuma imagem encontrada"
        )

    volume_names = get_ids(
        ["docker", "volume", "ls", "--quiet"]
    )

    if volume_names:
        if not execute_step(
            "Removendo todos os volumes",
            [
                "docker",
                "volume",
                "rm",
                "--force",
                *volume_names,
            ],
        ):
            success = False
    else:
        console.print(
            "[green]✔[/green] Nenhum volume encontrado"
        )

    remaining_steps = [
        (
            "Removendo redes personalizadas",
            ["docker", "network", "prune", "--force"],
        ),
        (
            "Removendo cache de build",
            ["docker", "builder", "prune", "--all", "--force"],
        ),
        (
            "Executando limpeza final",
            [
                "docker",
                "system",
                "prune",
                "--all",
                "--force",
                "--volumes",
            ],
        ),
    ]

    for title, command in remaining_steps:
        if not execute_step(title, command):
            success = False

    console.print()

    if success:
        console.print(
            "[bold green]Docker completamente zerado.[/bold green]\n"
            "Containers, imagens, volumes, redes e caches foram removidos."
        )
    else:
        console.print(
            "[bold yellow]"
            "O reset terminou, mas algumas etapas falharam."
            "[/bold yellow]"
        )

    show_disk_usage()


def get_ids(command: list[str]) -> list[str]:
    code, stdout, _ = run_command(command, timeout=30)

    if code != 0 or not stdout:
        return []

    return [
        line.strip()
        for line in stdout.splitlines()
        if line.strip()
    ]


def show_disk_usage() -> None:
    code, stdout, _ = run_command(
        ["docker", "system", "df"],
        timeout=30,
    )

    if code == 0:
        console.print(
            "\n[bold]Estado atual do Docker:[/bold]"
        )
        console.print(stdout)