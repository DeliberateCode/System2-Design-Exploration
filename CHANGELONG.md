# Changelog

## 0.1.0 — 2026-12-20

### Added

- Optional architecture exploration after Gate 2 approval and before design drafting. The parent orchestrator decides whether the choice warrants exploration.
- A read-only `design-explorer` role for independent proposals. The parent requests two candidates by default and at most three, without sharing proposals between explorers.
- Guidance for `design-architect` to compare proposals, write one coherent design, and explain rejected alternatives. Only the user approves Gate 3.
- [Usage instructions](docs/use.md) and smoke tests for composition, refresh, and removal on Claude Code, Codex, and Pi with System2 1.4.2.
