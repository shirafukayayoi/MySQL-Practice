from __future__ import annotations

from .cli import MySQLPracticeCLI


def main() -> int:
    cli = MySQLPracticeCLI()
    return cli.run()
