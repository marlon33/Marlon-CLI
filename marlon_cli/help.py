from __future__ import annotations

import argparse


class HelpFormatter(argparse.RawDescriptionHelpFormatter):
    """Preserva a formatação dos exemplos exibidos pelo argparse."""


def command_parser(subparsers, name: str, *, help_text: str, description: str, examples: str, aliases=None):
    return subparsers.add_parser(
        name,
        aliases=aliases or [],
        help=help_text,
        description=description,
        epilog=f"Exemplos:\n{examples}",
        formatter_class=HelpFormatter,
    )
