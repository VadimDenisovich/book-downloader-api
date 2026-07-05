from typer.testing import CliRunner

from books.cli.app import app

runner = CliRunner()


def test_doctor_lists_tools():
    result = runner.invoke(app, ["doctor"])
    assert result.exit_code == 0
    assert "calibre" in result.output


def test_convert_missing_file_fails():
    result = runner.invoke(app, ["convert", "/no/such/file.pdf", "--to", "epub"])
    assert result.exit_code != 0
