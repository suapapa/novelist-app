"""Workspace filesystem helpers under WS_ROOT."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from app.config import Settings
from app.skills.runner import uv_python_cmd

SLUG_RE = re.compile(r"[^\w]+", re.UNICODE)
SAFE_SEGMENT = re.compile(r"^[\w.\-]+$", re.UNICODE)


@dataclass(frozen=True)
class ProjectInfo:
    id: str
    title: str
    path: str
    updated_at: str | None


@dataclass(frozen=True)
class TreeNode:
    name: str
    path: str
    type: str  # file | directory
    children: list[TreeNode] | None = None


def slugify_title(title: str) -> str:
    slug = SLUG_RE.sub("-", title.strip().casefold()).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    return slug or "untitled-novel"


def ensure_workspace_root(settings: Settings) -> Path:
    root = settings.workspace_root
    root.mkdir(parents=True, exist_ok=True)
    return root


def list_projects(settings: Settings) -> list[ProjectInfo]:
    root = ensure_workspace_root(settings)
    projects: list[ProjectInfo] = []
    for child in sorted(root.iterdir(), key=lambda p: p.name.lower()):
        if not child.is_dir() or child.name.startswith("."):
            continue
        project_md = child / "project.md"
        if not project_md.is_file():
            continue
        title = _read_title(project_md) or child.name
        mtime = datetime.fromtimestamp(child.stat().st_mtime, tz=timezone.utc).isoformat()
        projects.append(
            ProjectInfo(
                id=child.name,
                title=title,
                path=str(child),
                updated_at=mtime,
            )
        )
    return projects


def project_dir(settings: Settings, project_id: str) -> Path:
    if not SAFE_SEGMENT.fullmatch(project_id):
        raise ValueError("invalid project id")
    root = ensure_workspace_root(settings)
    path = (root / project_id).resolve()
    if not path.is_relative_to(root):
        raise ValueError("project path escapes workspace root")
    return path


def create_project(settings: Settings, title: str, language: str | None = None) -> ProjectInfo:
    ensure_workspace_root(settings)
    slug = slugify_title(title)
    destination = project_dir(settings, slug)
    if destination.exists() and any(destination.iterdir()):
        raise FileExistsError(f"project already exists: {slug}")

    script = settings.engine_root / "skills" / "create-novel-project" / "scripts" / "create_novel_project.py"
    if not script.is_file():
        raise FileNotFoundError(f"create-novel-project harness missing: {script}")

    cmd = uv_python_cmd(
        str(script),
        "--project-root",
        str(destination),
        "--title",
        title.strip() or "Untitled Novel",
    )
    lang = language or settings.app_locale
    if lang:
        cmd.extend(["--language", lang])

    completed = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout or "unknown error").strip()
        raise RuntimeError(f"scaffold failed: {detail}")

    project_md = destination / "project.md"
    return ProjectInfo(
        id=slug,
        title=_read_title(project_md) or title,
        path=str(destination),
        updated_at=datetime.now(tz=timezone.utc).isoformat(),
    )


def build_tree(settings: Settings, project_id: str) -> TreeNode:
    root = project_dir(settings, project_id)
    if not root.is_dir():
        raise FileNotFoundError(f"project not found: {project_id}")
    return _tree_node(root, root)


def read_file(settings: Settings, project_id: str, rel_path: str) -> str:
    path = _resolve_file(settings, project_id, rel_path)
    if not path.is_file():
        raise FileNotFoundError(rel_path)
    return path.read_text(encoding="utf-8")


def write_file(settings: Settings, project_id: str, rel_path: str, content: str) -> None:
    path = _resolve_file(settings, project_id, rel_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _resolve_file(settings: Settings, project_id: str, rel_path: str) -> Path:
    root = project_dir(settings, project_id)
    if not root.is_dir():
        raise FileNotFoundError(f"project not found: {project_id}")
    cleaned = rel_path.replace("\\", "/").lstrip("/")
    if not cleaned or cleaned.endswith("/"):
        raise ValueError("invalid file path")
    for part in cleaned.split("/"):
        if part in ("", ".", "..") or not SAFE_SEGMENT.fullmatch(part):
            raise ValueError("invalid file path")
    path = (root / cleaned).resolve()
    if not path.is_relative_to(root):
        raise ValueError("file path escapes project root")
    return path


def _tree_node(root: Path, current: Path) -> TreeNode:
    rel = "." if current == root else current.relative_to(root).as_posix()
    if current.is_file():
        return TreeNode(name=current.name, path=rel, type="file")

    children: list[TreeNode] = []
    for child in sorted(current.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        if child.name.startswith(".") and child.name not in {".gitignore"}:
            continue
        if child.name == "__pycache__":
            continue
        children.append(_tree_node(root, child))
    return TreeNode(name=current.name if current != root else "", path=rel, type="directory", children=children)


def _read_title(project_md: Path) -> str | None:
    try:
        text = project_md.read_text(encoding="utf-8")
    except OSError:
        return None
    for line in text.splitlines():
        if line.startswith("title:"):
            return line.split(":", 1)[1].strip().strip("\"'")
        if line.startswith("# "):
            return line[2:].strip()
    return None
