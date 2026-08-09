---
name: create-novel-project
description: Initialize a safe, self-contained Markdown novel workspace from the Novelist plugin scaffold. Use only when the author explicitly asks to create a brand-new separate novel workspace and no active workspace is already bound. Do not use when a novelist-app project already exists under ws/, when CopilotKit/context supplies a projectId, or when the author is asking how to continue an open project.
---

# Create Novel Project

## Operating Contract

Create a novel source workspace from the scaffold bundled with this plugin. The
scaffold includes source directories, YAML-frontmatter templates, manuscript
markup rules, visual direction, and generated-output boundaries. It does not
copy another set of Agent Skills into the project; the installed Novelist plugin
continues to provide them.

### Host: novelist-app

In novelist-app the landing UI already runs the scaffold into `ws/<slug>/`
before chat starts. If an active `projectId` is bound, or the author says they
just created or opened a project, skip this skill entirely. Orient from
`project.md` (premise, genre, constraints) and the other writing skills.
Never present "프로젝트 생성" / "create the project" as the next step for an
already-open workspace.

Before running the bundled command, resolve `<skill-dir>` to the absolute
directory containing this `SKILL.md`.

## Workflow

1. Confirm the author explicitly wants a new separate workspace and that no
   active novelist-app projectId is already bound. If a workspace is open,
   stop and continue inside it instead.
2. Resolve the destination from the user's explicit path. If no path was given,
   use the current directory only when it is clearly the intended workspace;
   otherwise ask for the destination.
3. Gather a working title and BCP 47-style language tag when the user supplied
   them. Both are optional: the defaults remain `Untitled Novel` and `ko`.
4. Inspect the destination before writing. Preserve unrelated existing files.
5. Run the bundled initializer:

```bash
python3 "<skill-dir>/scripts/create_novel_project.py" \
  --project-root /absolute/path/to/novel \
  --title "Working Title" \
  --language ko
```

6. Do not pass `--force` merely because the destination exists. The initializer
   performs a complete collision preflight and writes nothing when a scaffold
   file would be overwritten. Use `--force` only after the user explicitly asks
   to replace the plugin-managed scaffold files.
7. Verify `project.md`, `AGENTS.md`, the source directories and templates, and
   `published/.gitignore`. Run `git status --short` when the destination is
   inside a Git repository.
8. Summarize the created paths and suggest the next relevant plugin skill, such
   as `create-setting`, `create-character`, or `create-plot`. Let the host
   apply its own invocation syntax.

## Safety Rules

- Never initialize into the plugin installation itself.
- Never delete unrelated destination files.
- Never copy `.git`, `.codex`, generated EPUB output, or project-local skill
  duplicates into the new workspace.
- Treat the copied Markdown files as canonical source and `published/` as
  generated output.
- Do not commit unless the user asks.
