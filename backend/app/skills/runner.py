"""Subprocess runner for Novelist skill harness scripts."""

from __future__ import annotations

import json
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from app.config import Settings

BACKEND_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class HarnessResult:
    ok: bool
    exit_code: int
    stdout: str
    stderr: str
    command: list[str]


def skill_dir(settings: Settings, skill_name: str) -> Path:
    path = settings.engine_root / "skills" / skill_name
    if not path.is_dir():
        raise FileNotFoundError(f"skill not found: {skill_name}")
    return path


def uv_python_cmd(*args: str) -> list[str]:
    """Build a `uv run python ...` command scoped to the backend project."""
    return ["uv", "run", "--project", str(BACKEND_ROOT), "python", *args]


def run_python_script(
    script: Path,
    args: list[str],
    *,
    cwd: Path | None = None,
    timeout: int = 300,
) -> HarnessResult:
    cmd = uv_python_cmd(str(script), *args)
    completed = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=str(cwd) if cwd else None,
        timeout=timeout,
        check=False,
    )
    return HarnessResult(
        ok=completed.returncode == 0,
        exit_code=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
        command=cmd,
    )


def run_json_input_script(
    settings: Settings,
    *,
    skill_name: str,
    script_name: str,
    project_root: Path,
    payload: dict | str,
    extra_args: list[str] | None = None,
    force: bool = False,
) -> HarnessResult:
    script = skill_dir(settings, skill_name) / "scripts" / script_name
    if not script.is_file():
        raise FileNotFoundError(script)

    if isinstance(payload, str):
        raw = payload
    else:
        raw = json.dumps(payload, ensure_ascii=False, indent=2)

    with tempfile.TemporaryDirectory(prefix="novelist-skill-") as tmp:
        input_path = Path(tmp) / "input.json"
        input_path.write_text(raw, encoding="utf-8")
        args = [
            "--project-root",
            str(project_root),
            "--input",
            str(input_path),
        ]
        if force:
            args.append("--force")
        if extra_args:
            args.extend(extra_args)
        return run_python_script(script, args, cwd=script.parent)


def format_result(result: HarnessResult) -> str:
    parts = [
        f"exit_code={result.exit_code}",
        f"ok={result.ok}",
    ]
    if result.stdout.strip():
        parts.append("--- stdout ---\n" + result.stdout.strip())
    if result.stderr.strip():
        parts.append("--- stderr ---\n" + result.stderr.strip())
    return "\n".join(parts)
