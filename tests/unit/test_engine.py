from pathlib import Path

import pytest

from books.convert.runner import run_tool
from books.convert.workspace import Workspace
from books.exceptions import ExternalToolError


def test_run_tool_captures_output():
    res = run_tool(["echo", "hello"])
    assert res.returncode == 0
    assert "hello" in res.stdout


def test_run_tool_raises_on_nonzero():
    with pytest.raises(ExternalToolError, match="кодом 1"):
        run_tool(["sh", "-c", "echo boom >&2; exit 1"])


def test_run_tool_raises_on_missing_binary():
    with pytest.raises(ExternalToolError, match="не найден"):
        run_tool(["definitely-not-a-real-binary-xyz"])


def test_workspace_cleans_up(tmp_path: Path):
    with Workspace(tmp_path) as ws:
        inner = ws.path
        (inner / "step0.pdf").write_bytes(b"x")
        assert inner.exists()
    assert not inner.exists()


def test_workspace_cleans_up_on_error(tmp_path: Path):
    with pytest.raises(ValueError):
        with Workspace(tmp_path) as ws:
            inner = ws.path
            raise ValueError("boom")
    assert not inner.exists()


from books.convert.adapters.base import BaseAdapter  # noqa: E402
from books.convert.engine import ConversionEngine  # noqa: E402
from books.convert.graph import Edge  # noqa: E402
from books.core.enums import Format  # noqa: E402


class FakeAdapter(BaseAdapter):
    name = "fake"
    binary = "true"

    def __init__(self, edges):
        self._edges = edges
        self.calls = []

    def edges(self):
        return self._edges

    def convert(self, src, dst, edge):
        self.calls.append((edge.src, edge.dst))
        dst.write_bytes(src.read_bytes() + b">" + edge.dst.value.encode())


def test_engine_runs_multi_hop_and_cleans_tmp(tmp_path):
    fake = FakeAdapter([
        Edge(Format.PDF, Format.HTML, "fake", 1),
        Edge(Format.HTML, Format.EPUB, "fake", 1),
    ])
    engine = ConversionEngine(adapters=[fake], tmp_dir=tmp_path / "tmp")
    src = tmp_path / "book.pdf"
    src.write_bytes(b"%PDF-1.7\n")
    out = engine.convert(src, Format.EPUB, output_dir=tmp_path / "out")

    assert out == tmp_path / "out" / "book.epub"
    assert out.exists()
    assert fake.calls == [(Format.PDF, Format.HTML), (Format.HTML, Format.EPUB)]
    assert list((tmp_path / "tmp").iterdir()) == []  # workspace удалён


def test_engine_same_format_just_copies(tmp_path):
    engine = ConversionEngine(adapters=[], tmp_dir=tmp_path / "tmp")
    src = tmp_path / "book.pdf"
    src.write_bytes(b"%PDF-1.7\n")
    out = engine.convert(src, Format.PDF, output_dir=tmp_path / "out")
    assert out.read_bytes() == src.read_bytes()


def test_engine_persists_conversion_job(tmp_path):
    from sqlalchemy import select

    from books.core.db import session_scope
    from books.core.enums import JobStatus
    from books.core.models import ConversionJob

    fake = FakeAdapter([Edge(Format.PDF, Format.EPUB, "fake", 1)])
    engine = ConversionEngine(adapters=[fake], tmp_dir=tmp_path / "tmp")
    src = tmp_path / "book.pdf"
    src.write_bytes(b"%PDF-1.7\n")
    engine.convert(src, Format.EPUB, output_dir=tmp_path / "out")

    with session_scope() as s:
        job = s.scalars(select(ConversionJob)).one()
        assert job.status == JobStatus.DONE
        assert job.route == ["fake:pdf→epub"]
        assert job.dst_path.endswith("book.epub")
        assert job.duration_sec is not None
