from __future__ import annotations

import os
import platform
import socket

import psutil
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from marlon_cli.utils import command_exists, human_bytes, run_command

console = Console()


def register(subparsers) -> None:
    from marlon_cli.help import command_parser

    parser = command_parser(
        subparsers,
        "status",
        help_text="Exibe métricas gerais do computador.",
        description="Mostra CPU, memória, disco, bateria, temperatura, Docker, IP e atualizações.",
        examples="  marlon status\n  marlon",
    )
    parser.set_defaults(handler=run)


def _temperature() -> str:
    try:
        temperatures = psutil.sensors_temperatures()
    except (AttributeError, OSError):
        return "Indisponível"

    preferred = ("coretemp", "k10temp", "acpitz", "thinkpad")

    for name in preferred:
        entries = temperatures.get(name, [])
        if entries:
            current = max(entry.current for entry in entries)
            return f"{current:.0f} °C"

    for entries in temperatures.values():
        if entries:
            return f"{entries[0].current:.0f} °C"

    return "Indisponível"


def _battery() -> str:
    try:
        battery = psutil.sensors_battery()
    except (AttributeError, OSError):
        return "Não detectada"

    if battery is None:
        return "Não detectada"

    state = "Carregando" if battery.power_plugged else "Na bateria"
    return f"{battery.percent:.0f}% — {state}"


def _local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("1.1.1.1", 80))
            return sock.getsockname()[0]
    except OSError:
        return "Indisponível"


def _update_count() -> str:
    if not command_exists("apt"):
        return "APT não encontrado"

    code, stdout, _ = run_command(["apt", "list", "--upgradable"], timeout=20)
    if code != 0:
        return "Não foi possível consultar"

    lines = [line for line in stdout.splitlines() if "/" in line]
    return str(len(lines))


def _docker_summary() -> str:
    if not command_exists("docker"):
        return "Docker não instalado"

    code, stdout, _ = run_command(
        ["docker", "ps", "-a", "--format", "{{.State}}"],
        timeout=5,
    )
    if code != 0:
        return "Docker indisponível"

    states = stdout.splitlines()
    running = sum(state == "running" for state in states)
    return f"{running} rodando / {len(states)} total"


def run(_args) -> None:
    cpu_percent = psutil.cpu_percent(interval=0.5)
    memory = psutil.virtual_memory()
    root_disk = psutil.disk_usage("/")
    boot_time = psutil.boot_time()
    uptime_seconds = max(0, int(__import__("time").time() - boot_time))
    uptime = __import__("datetime").timedelta(seconds=uptime_seconds)

    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column(style="bold cyan", no_wrap=True)
    table.add_column()

    table.add_row("Sistema", f"{platform.system()} {platform.release()}")
    table.add_row("Host", platform.node())
    table.add_row("CPU", f"{cpu_percent:.1f}% — {psutil.cpu_count(logical=True)} threads")
    table.add_row("Temperatura", _temperature())
    table.add_row(
        "Memória",
        f"{human_bytes(memory.used)} / {human_bytes(memory.total)} ({memory.percent:.1f}%)",
    )
    table.add_row(
        "Disco /",
        f"{human_bytes(root_disk.used)} / {human_bytes(root_disk.total)} ({root_disk.percent:.1f}%)",
    )
    table.add_row("Bateria", _battery())
    table.add_row("Docker", _docker_summary())
    table.add_row("IP local", _local_ip())
    table.add_row("Atualizações", _update_count())
    table.add_row("Uptime", str(uptime).split(".")[0])
    table.add_row("Usuário", os.getenv("USER", "desconhecido"))

    console.print(
        Panel(
            table,
            title="[bold]💻 Marlon System Monitor[/bold]",
            border_style="cyan",
        )
    )
