from pathlib import Path

import pytest

from books.convert.graph import Edge
from books.core.enums import Format


@pytest.fixture
def fake_run(monkeypatch):
    calls: list[list[str]] = []

    def _fake(cmd, **kwargs):
        calls.append(cmd)
        # эмулируем создание выходного файла последним аргументом-путём
        for a in reversed(cmd):
            if "/" in a and "." in Path(a).name:
                Path(a).parent.mkdir(parents=True, exist_ok=True)
                Path(a).write_bytes(b"out")
                break
        return None

    for mod in ("calibre", "pandoc", "djvu", "ocrmypdf"):
        monkeypatch.setattr(f"books.convert.adapters.{mod}.run_tool", _fake)
    return calls


def test_calibre_builds_command(tmp_path, fake_run):
    from books.convert.adapters.calibre import CalibreAdapter

    a = CalibreAdapter()
    src, dst = tmp_path / "b.epub", tmp_path / "b.pdf"
    src.write_bytes(b"x")
    a.convert(src, dst, Edge(Format.EPUB, Format.PDF, "calibre", 2))
    assert fake_run[0][0] == "ebook-convert"
    assert fake_run[0][1:3] == [str(src), str(dst)]


def test_pandoc_plain_writer_for_txt(tmp_path, fake_run):
    from books.convert.adapters.pandoc import PandocAdapter

    a = PandocAdapter()
    src, dst = tmp_path / "b.md", tmp_path / "b.txt"
    src.write_text("# hi")
    a.convert(src, dst, Edge(Format.MD, Format.TXT, "pandoc", 1))
    assert "-t" in fake_run[0] and "plain" in fake_run[0]


def test_passthrough_copies(tmp_path):
    from books.convert.adapters.passthrough import PassthroughAdapter

    a = PassthroughAdapter()
    src, dst = tmp_path / "b.txt", tmp_path / "b.md"
    src.write_text("plain")
    a.convert(src, dst, Edge(Format.TXT, Format.MD, "passthrough", 1))
    assert dst.read_text() == "plain"


def test_every_adapter_declares_valid_edges():
    from books.convert.adapters import ALL_ADAPTERS

    for adapter in ALL_ADAPTERS:
        for e in adapter.edges():
            assert e.adapter == adapter.name
            assert e.src != e.dst
