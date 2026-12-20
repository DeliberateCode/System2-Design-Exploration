# Design exploration for System2

Optional divergent architecture exploration before System2 Gate 3. Compare independent proposals **before** the architect drafts a design, without adding a gate, a required artifact or another design owner.

`design-exploration` **0.1.0** · [MIT](LICENSE) · Checked with the Claude Code, Codex and Pi compilers in [System2 1.4.2 (`782c806`)](https://github.com/DeliberateCode/System2/tree/782c8061a1b3661bb94438700c9adc18349e5a76).

## When to ask

In an active System2 workflow, for example:

> System2, before Gate 3, explore alternatives for importing large files if eligible. Compare keeping imports in the application to minimize migration work with isolating them in a worker to contain failures.

After Gate 2 approval and before drafting, the parent orchestrator can consider exploration on request or when it identifies a material choice. The decision must be consequential or costly to reverse, and the approved requirements must support comparing at least two plausible architectures that differ materially in boundaries, interfaces, data models, migration paths or operations. **The parent still decides.**

Skip even on request when:

- Requirements are incomplete or unapproved.
- The work is a narrow fix or routine maintenance.
- Requirements or the existing architecture dictate the design.
- The choice is low-risk and easy to reverse.
- Implementation is mainly sequential with no material architectural uncertainty.

## What changes

- If exploring, the parent requests **two candidates by default, three at most**, in one blind round. Each `design-explorer` gets the same approved context and requirements but a different hypothesis drawn from the problem, not a fixed persona. Each returns one advisory proposal. No writes, peer debate, voting, further delegation or consensus rounds.
- Explorers must not see each other's proposals, even through conversation history. The parent runs them in parallel only if the host safely permits it. Otherwise it uses isolated sequential runs (single-mode on Pi), or skips dispatch if it cannot keep them blind and read-only. It reports failures and passes on only complete, independent replies.
- `design-architect` weighs the tradeoffs against approved goals, constraints, invariants and quality priorities. It writes one coherent design in its own words, combining ideas only where boundaries and invariants agree. It explains rejections in **Alternatives Considered** and raises unresolved choices through the parent. Only the architect writes `spec/design.md`, `spec/interfaces.json` and `spec/module-boundaries.json`. Without candidates, drafting proceeds as usual.

Extra runs increase token cost and add latency, especially in sequence. There is no time or token guarantee. Blind answers can still share assumptions and miss the same risks. Different model families may help where available, but are optional; the overlay does not select or route models.

The host controls tools, permissions and isolation. Guidance is not a sandbox. Requests and proposals are not approvals: all existing gates and approval rules remain in place. **Only you approve Gate 3.**

## Compose in a project

1. [Install System2 for your host](https://github.com/DeliberateCode/System2/blob/782c8061a1b3661bb94438700c9adc18349e5a76/docs/installation.md) and have Python 3.11+ available as `python3`.
2. From a trusted GitHub copy of this repository, use **Code → Download ZIP** and extract it to a stable location, or clone in a terminal (replace both placeholders):

   ```sh
   git clone '<clone URL copied from GitHub>' /absolute/path/to/checkout
   ```

3. Check that `plugin/system2.overlay.json` is present. Open the root of a **separate trusted project** in your host. Replace `/absolute/path/to/checkout/plugin` below with the absolute local path to that `plugin/` directory, **not** the repository root, manifest file or Git URL. Keep the source there for later refreshes.

Choose one host below. Send one command at a time **in the host, not a shell**. Start with **Preview**. The path examples select just this overlay. If you use others, preview the full set you intend to keep instead.

**Apply**, profile activation, refresh and removal each show a preview before writing. Check the project, paths, planned changes, warnings and deferred items. Explicitly approve only the intended changes. After a change, run doctor and start a **fresh conversation**. Compose does not start work; use **Start** with your actual task.

**Optional profiles:** After applying, save once under an unused name such as `exploration`. This captures the **entire applied overlay set** in `~/.system2/profiles.json`, shared across hosts and projects for your user. Saving does not activate anything. To reuse it instead of supplying paths, run **Activate** separately in each destination project and host.

### Claude Code

| Action | Command |
| --- | --- |
| Preview only | `/system2:compose --dry-run /absolute/path/to/checkout/plugin` |
| Apply | `/system2:compose /absolute/path/to/checkout/plugin` |
| Check | `/system2:doctor` |
| Start | `/system2:run <task>` |
| Save profile | `/system2:compose --save-profile exploration` |
| Activate profile | `/system2:compose --profile exploration` |
| Refresh from lock | `/system2:compose --from-lock` |
| Remove | `/system2:compose --uninstall design-exploration` |

### Codex

| Action | Command |
| --- | --- |
| Preview only | `$system2:system2-compose --dry-run /absolute/path/to/checkout/plugin` |
| Apply | `$system2:system2-compose /absolute/path/to/checkout/plugin` |
| Check | `$system2:system2-doctor` |
| Start | `$system2:system2 <task>` |
| Save profile | `$system2:system2-compose --save-profile exploration` |
| Activate profile | `$system2:system2-compose --profile exploration` |
| Refresh from lock | `$system2:system2-compose --from-lock` |
| Remove | `$system2:system2-compose --uninstall design-exploration` |

### Pi

| Action | Command |
| --- | --- |
| Preview only | `/system2-compose --dry-run /absolute/path/to/checkout/plugin` |
| Apply | `/system2-compose /absolute/path/to/checkout/plugin` |
| Check | `/system2-doctor` |
| Start | `/system2 <task>` |
| Save profile | `/system2-compose --save-profile exploration` |
| Activate profile | `/system2-compose --profile exploration` |
| Refresh from lock | `/system2-compose --from-lock` |
| Remove | `/system2-compose --uninstall design-exploration` |

## Refresh or roll back

After updating System2 or the overlay, preview **Refresh from lock** to reread the recorded local sources. To roll back, use **Remove** by manifest name on each affected target. Review the preview before approving, then start a fresh conversation. Other overlays remain; removing the last restores base System2. An uncomposed checkout has no effect.

For local verification, run `make test` and `python3 scripts/sync_version.py --check` in this checkout with Python 3.11+ (`SYSTEM2_ROOT` defaults to `../System2`). These check compiler output and version consistency, not live agent behavior. See [Usage and troubleshooting](docs/use.md) for expected results and recovery steps.
