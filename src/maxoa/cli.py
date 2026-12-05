import click

from maxoa.generate import generate
from maxoa.merge import merge
from maxoa.validate import validate


@click.group()
def cli() -> None:
    """MAxO annotation pipeline."""


cli.add_command(generate)
cli.add_command(merge)
cli.add_command(validate)
