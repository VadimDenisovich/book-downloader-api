import typer

from books.cli.convert_cmd import convert
from books.cli.doctor_cmd import doctor
from books.cli.download_cmd import download
from books.cli.formats_cmd import formats
from books.cli.get_cmd import get
from books.cli.history_cmd import history

app = typer.Typer(name="books", help="Конвертация и поиск книг", no_args_is_help=True)
app.command()(convert)
app.command()(doctor)
app.command()(formats)
app.command()(history)
app.command()(get)
app.command()(download)


def main() -> None:
    app()
