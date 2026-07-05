import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from books.exceptions import ExternalToolError


@dataclass(frozen=True)
class ToolResult:
    returncode: int
    stdout: str
    stderr: str
    duration_sec: float


def run_tool(cmd: list[str], *, timeout: int = 600, cwd: Path | None = None) -> ToolResult:
    start = time.monotonic()
    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd,
        )
    except FileNotFoundError as e:
        raise ExternalToolError(f"Инструмент не найден: {cmd[0]}") from e
    except subprocess.TimeoutExpired as e:
        raise ExternalToolError(f"Таймаут {timeout}с: {' '.join(cmd)}") from e

    duration = time.monotonic() - start
    if proc.returncode != 0:
        raise ExternalToolError(
            f"{cmd[0]} завершился с кодом {proc.returncode}:\n{proc.stderr[-2000:]}"
        )
    return ToolResult(proc.returncode, proc.stdout, proc.stderr, duration)
