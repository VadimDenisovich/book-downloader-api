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
