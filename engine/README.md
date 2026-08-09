# Novelist engine payload

Canonical Novelist scaffold and skills copied from `_ref/novelist` for runtime use.

| Path | Source |
| --- | --- |
| `assets/scaffold/` | `plugins/novelist/assets/scaffold/` |
| `skills/` | `plugins/novelist/skills/` |
| `AGENTS.md` | scaffold agent instructions (convenience copy) |

Layout mirrors the Novelist plugin root so skill scripts resolve
`plugin_root()/assets/scaffold` correctly.

Do not import `_ref/` at runtime. To refresh from upstream, re-copy these trees and review diffs.
