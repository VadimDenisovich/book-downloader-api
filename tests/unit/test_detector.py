from pathlib import Path

import pytest

from books.core.enums import Format
from books.detect.detector import detect_format
from books.exceptions import FormatDetectionError


def test_detects_fb2_by_xml_root(tmp_path: Path):
    f = tmp_path / "book.fb2"
    f.write_text('<?xml version="1.0"?><FictionBook xmlns="...">...</FictionBook>')
    assert detect_format(f) == Format.FB2


def test_detects_md_by_extension_for_plain_text(tmp_path: Path):
    f = tmp_path / "notes.md"
    f.write_text("# Заголовок\n\nтекст")
    assert detect_format(f) == Format.MD


def test_plain_text_without_md_extension_is_txt(tmp_path: Path):
    f = tmp_path / "notes.txt"
    f.write_text("просто текст")
    assert detect_format(f) == Format.TXT


def test_pdf_by_magic(tmp_path: Path):
    f = tmp_path / "x.bin"  # намеренно чужое расширение
    f.write_bytes(b"%PDF-1.7\n%%EOF\n")
    assert detect_format(f) == Format.PDF


def test_unknown_raises(tmp_path: Path):
    f = tmp_path / "x.xyz"
    f.write_bytes(b"\x00\x01\x02\x03")
    with pytest.raises(FormatDetectionError):
        detect_format(f)
