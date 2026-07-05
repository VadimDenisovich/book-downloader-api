import pytest

from books.convert.engine import ConversionEngine
from books.core.enums import Format

pytestmark = pytest.mark.external

SAMPLE_MD = "# Глава 1\n\nПервый абзац.\n\n## Раздел\n\nВторой абзац.\n"


@pytest.fixture
def engine(tmp_path):
    return ConversionEngine(tmp_dir=tmp_path / "tmp")


@pytest.mark.parametrize("dst", [Format.EPUB, Format.HTML, Format.DOCX, Format.FB2, Format.PDF])
def test_md_to_common_formats(engine, tmp_path, dst):
    src = tmp_path / "book.md"
    src.write_text(SAMPLE_MD)
    out = engine.convert(src, dst, output_dir=tmp_path / "out")
    assert out.exists() and out.stat().st_size > 0


def test_roundtrip_epub_to_pdf_to_epub(engine, tmp_path):
    src = tmp_path / "book.md"
    src.write_text(SAMPLE_MD)
    epub = engine.convert(src, Format.EPUB, output_dir=tmp_path / "o1")
    pdf = engine.convert(epub, Format.PDF, output_dir=tmp_path / "o2")
    epub2 = engine.convert(pdf, Format.EPUB, output_dir=tmp_path / "o3")
    assert epub2.exists() and epub2.stat().st_size > 0
