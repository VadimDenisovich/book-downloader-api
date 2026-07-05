import typer

from books.cli.convert_cmd import convert
from books.cli.doctor_cmd import doctor
from books.cli.formats_cmd import formats
from books.cli.history_cmd import history

app = typer.Typer(name="books", help="Конвертация и поиск книг", no_args_is_help=True)
app.command()(convert)
app.command()(doctor)
app.command()(formats)
app.command()(history)
# get/download регистрируются в фазе 3


def main() -> None:
    app()
