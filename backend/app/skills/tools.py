"""ADK FunctionTool wrappers around Novelist harness scripts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from google.adk.tools import FunctionTool
from google.adk.tools.tool_context import ToolContext

from app.config import Settings, get_settings
from app.project_binding import resolve_project_id
from app.skills import runner
from app.workspace import service


def _settings() -> Settings:
    return get_settings()


def _pid(project_id: str | None, tool_context: ToolContext | None) -> str:
    state = getattr(tool_context, "state", None) if tool_context is not None else None
    return resolve_project_id(project_id, state)


def _project_root(project_id: str) -> Path:
    path = service.project_dir(_settings(), project_id)
    if not path.is_dir():
        raise FileNotFoundError(f"project not found: {project_id}")
    return path


def create_novel_project(title: str, language: str | None = None) -> str:
    """Create a brand-new novel workspace under ws/ from the Novelist scaffold.

    Do not call this when CopilotKit/context already has an active projectId or
    when the author is continuing an open workspace — the app UI scaffolds new
    projects before chat starts. Use only for an explicit request to create a
    separate additional workspace.
    """
    project = service.create_project(_settings(), title, language)
    return json.dumps(
        {
            "id": project.id,
            "title": project.title,
            "path": project.path,
        },
        ensure_ascii=False,
    )


def write_character(
    project_id: str,
    payload_json: str,
    force: bool = False,
    tool_context: ToolContext | None = None,
) -> str:
    """Write characters/*.md from reviewed JSON via create-character harness.

    payload_json must include at least: id, slug, name, role, status, tags.
    Load create-character SKILL.md for the full schema before calling.
    """
    pid = _pid(project_id, tool_context)
    result = runner.run_json_input_script(
        _settings(),
        skill_name="create-character",
        script_name="write_character.py",
        project_root=_project_root(pid),
        payload=payload_json,
        force=force,
    )
    return runner.format_result(result)


def write_setting(
    project_id: str,
    payload_json: str,
    force: bool = False,
    tool_context: ToolContext | None = None,
) -> str:
    """Write world/*.md from reviewed JSON via create-setting harness."""
    pid = _pid(project_id, tool_context)
    result = runner.run_json_input_script(
        _settings(),
        skill_name="create-setting",
        script_name="write_setting.py",
        project_root=_project_root(pid),
        payload=payload_json,
        force=force,
    )
    return runner.format_result(result)


def write_material(
    project_id: str,
    payload_json: str,
    force: bool = False,
    tool_context: ToolContext | None = None,
) -> str:
    """Write materials/*.md from reviewed JSON via create-material harness."""
    pid = _pid(project_id, tool_context)
    result = runner.run_json_input_script(
        _settings(),
        skill_name="create-material",
        script_name="write_material.py",
        project_root=_project_root(pid),
        payload=payload_json,
        force=force,
    )
    return runner.format_result(result)


def write_plot(
    project_id: str,
    payload_json: str,
    force: bool = False,
    tool_context: ToolContext | None = None,
) -> str:
    """Write plot/*.md from reviewed JSON via create-plot harness."""
    pid = _pid(project_id, tool_context)
    result = runner.run_json_input_script(
        _settings(),
        skill_name="create-plot",
        script_name="write_plot.py",
        project_root=_project_root(pid),
        payload=payload_json,
        force=force,
    )
    return runner.format_result(result)


def write_chapter(
    project_id: str,
    payload_json: str,
    dry_run: bool = False,
    tool_context: ToolContext | None = None,
) -> str:
    """Create a guarded chapter file via novel-story-telling write_chapter.py."""
    pid = _pid(project_id, tool_context)
    extra = ["--dry-run"] if dry_run else None
    result = runner.run_json_input_script(
        _settings(),
        skill_name="novel-story-telling",
        script_name="write_chapter.py",
        project_root=_project_root(pid),
        payload=payload_json,
        extra_args=extra,
    )
    return runner.format_result(result)


def build_story_context(
    project_id: str,
    chapter: int,
    recent: int = 3,
    query: str = "",
    max_tokens: int = 6000,
    tool_context: ToolContext | None = None,
) -> str:
    """Build a bounded chapter context pack."""
    pid = _pid(project_id, tool_context)
    settings = _settings()
    script = runner.skill_dir(settings, "novel-story-telling") / "scripts" / "build_story_context.py"
    args = [
        "--project-root",
        str(_project_root(pid)),
        "--chapter",
        str(chapter),
        "--recent",
        str(recent),
        "--max-tokens",
        str(max_tokens),
        "--format",
        "markdown",
    ]
    if query:
        args.extend(["--query", query])
    return runner.format_result(runner.run_python_script(script, args))


def check_continuity(
    project_id: str,
    strict: bool = False,
    tool_context: ToolContext | None = None,
) -> str:
    """Run continuity checks for the project."""
    pid = _pid(project_id, tool_context)
    settings = _settings()
    script = runner.skill_dir(settings, "novel-story-telling") / "scripts" / "check_continuity.py"
    args = ["--project-root", str(_project_root(pid)), "--format", "markdown"]
    if strict:
        args.append("--strict")
    return runner.format_result(runner.run_python_script(script, args))


def update_story_ledger(
    project_id: str,
    payload_json: str,
    dry_run: bool = False,
    tool_context: ToolContext | None = None,
) -> str:
    """Update continuity ledger from a reviewed fact-card JSON."""
    pid = _pid(project_id, tool_context)
    extra = ["--dry-run"] if dry_run else None
    result = runner.run_json_input_script(
        _settings(),
        skill_name="novel-story-telling",
        script_name="update_story_ledger.py",
        project_root=_project_root(pid),
        payload=payload_json,
        extra_args=extra,
    )
    return runner.format_result(result)


def inventory_review(
    project_id: str,
    mode: str,
    targets: list[str] | None = None,
    chapters: list[int] | None = None,
    tool_context: ToolContext | None = None,
) -> str:
    """Run analytical-review inventory (read-only by default)."""
    pid = _pid(project_id, tool_context)
    settings = _settings()
    script = runner.skill_dir(settings, "analytical-review") / "scripts" / "inventory_review.py"
    args = ["--project-root", str(_project_root(pid)), "--mode", mode]
    for target in targets or []:
        args.extend(["--target", target])
    for chapter in chapters or []:
        args.extend(["--chapter", str(chapter)])
    return runner.format_result(runner.run_python_script(script, args))


def publish_epub(
    project_id: str,
    title: str | None = None,
    author: str | None = None,
    language: str | None = None,
    tool_context: ToolContext | None = None,
) -> str:
    """Build validated EPUB via publish-novel harness."""
    pid = _pid(project_id, tool_context)
    settings = _settings()
    script = runner.skill_dir(settings, "publish-novel") / "scripts" / "build_epub.py"
    args = ["--project-root", str(_project_root(pid))]
    if title:
        args.extend(["--title", title])
    if author:
        args.extend(["--author", author])
    if language:
        args.extend(["--language", language])
    return runner.format_result(runner.run_python_script(script, args, timeout=600))


def invoke_image_provider(
    prompt: str,
    output_relpath: str,
    project_id: str,
    tool_context: ToolContext | None = None,
) -> str:
    """Optional visual asset generation (cover UX deferred; tool remains available)."""
    pid = _pid(project_id, tool_context)
    settings = _settings()
    script = runner.skill_dir(settings, "create-visual-asset") / "scripts" / "invoke_image_provider.py"
    root = _project_root(pid)
    output = (root / output_relpath).resolve()
    if not output.is_relative_to(root):
        raise ValueError("output path escapes project")
    output.parent.mkdir(parents=True, exist_ok=True)
    args = ["--prompt", prompt, "--output", str(output)]
    return runner.format_result(runner.run_python_script(script, args))


def read_workspace_file(
    project_id: str,
    rel_path: str,
    tool_context: ToolContext | None = None,
) -> str:
    """Read a Markdown (or text) file from the active novel workspace."""
    pid = _pid(project_id, tool_context)
    return service.read_file(_settings(), pid, rel_path)


def write_workspace_file(
    project_id: str,
    rel_path: str,
    content: str,
    tool_context: ToolContext | None = None,
) -> str:
    """Write a text file into the novel workspace (templates, outlines, etc.)."""
    pid = _pid(project_id, tool_context)
    service.write_file(_settings(), pid, rel_path, content)
    return f"saved:{rel_path}"


def list_workspace_tree(project_id: str, tool_context: ToolContext | None = None) -> str:
    """Return a compact file tree for the project."""
    pid = _pid(project_id, tool_context)
    tree = service.build_tree(_settings(), pid)

    def walk(node: service.TreeNode, indent: int = 0) -> list[str]:
        pad = "  " * indent
        if node.type == "file":
            return [f"{pad}- {node.path}"]
        lines: list[str] = []
        if node.path != ".":
            lines.append(f"{pad}{node.name}/")
        for child in node.children or []:
            lines.extend(walk(child, indent + (0 if node.path == "." else 1)))
        return lines

    return "\n".join(walk(tree))


def load_skill_guide(skill_name: str) -> str:
    """Load SKILL.md guidance for a Novelist skill."""
    path = runner.skill_dir(_settings(), skill_name) / "SKILL.md"
    return path.read_text(encoding="utf-8")


def build_skill_tools() -> list[Any]:
    """All ADK tools exposed to the Novelist agent."""
    funcs = [
        create_novel_project,
        write_character,
        write_setting,
        write_material,
        write_plot,
        write_chapter,
        build_story_context,
        check_continuity,
        update_story_ledger,
        inventory_review,
        publish_epub,
        invoke_image_provider,
        read_workspace_file,
        write_workspace_file,
        list_workspace_tree,
        load_skill_guide,
    ]
    return [FunctionTool(func) for func in funcs]
