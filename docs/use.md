# Using design exploration

Use the [setup steps and command tables](../README.md#compose-in-a-project) for the first preview and apply. The target is **one project and one host**. Applying in Codex, for example, does not enable exploration in Pi in the same checkout.

## Check the active target

After installing System2, restart Claude Code or Codex; restart Pi or run `/reload`. No project initialization or edits to `CLAUDE.md` or `AGENTS.md` are needed.

Before approving a composition, check the project root, the local `plugin/` path you supplied and the files in the preview. With this overlay alone on System2 1.4.2, expect a Gate 3 consultation (`design-exploration-consult`), `design-explorer` and architect guidance (`design-exploration-synthesis`), with nothing deferred. Stop and review unexpected omissions, warnings or removals. If inputs change, preview again.

Run the read-only doctor after applying. The status below is for the **overlay check** with the composition present, not the overall workflow.

| Host | Doctor | Expected status | Project lock |
| --- | --- | --- | --- |
| Claude Code | `/system2:doctor` | `current` | `spec/overlay-manifest.lock` |
| Codex | `$system2:system2-doctor` | `ok` | `.system2/codex/system2.codex.lock.json` |
| Pi | `/system2-doctor` | `ok` | `.system2/pi/system2.pi.lock.json` |

In a fresh conversation, invoke the workflow explicitly with `/system2:run <task>` (Claude Code), `$system2:system2 <task>` (Codex) or `/system2 <task>` (Pi). Neither doctor nor a saved profile starts it. Ordinary chat does not activate the workflow.

**No candidates?** First check the target and lock. If current, check [eligibility and skips](../README.md#when-to-ask). The parent can decline even an explicit request. If only one explorer returns a usable report, the architect has no second proposal to compare it with. Look for tradeoffs and rejection reasons in the design's **Alternatives Considered**, not separate explorer files.

## Reuse a set or refresh this project?

- **Reuse:** Save from a target whose applied set you want to reproduce. `--save-profile exploration` saves the full list of source paths from the lock, in order, to `~/.system2/profiles.json`. It doesn't copy the overlays. Inspect the set before activating it with `--profile exploration` on another target. Saving or editing a profile does not update projects.
- **Refresh:** After an overlay or System2 update, `--from-lock` uses this target's recorded paths. It does not pick up a changed profile definition. To use a revised profile, preview and activate it again instead.

| Host | Inspect the shared profile | Preview a target refresh only |
| --- | --- | --- |
| Claude Code | `/system2:profile list --profile exploration` | `/system2:compose --dry-run --from-lock` |
| Codex | `$system2:system2-profile inspect exploration` | `$system2:system2-compose --dry-run --from-lock` |
| Pi | `/system2-profile inspect exploration` | `/system2-compose --dry-run --from-lock` |

To proceed with a refresh, repeat without `--dry-run`, review the preview and explicitly approve. Run doctor again and start a fresh conversation.

**Missing or stale source:** Locks and profiles refer to local paths. Restore the trusted source at the recorded path before retrying. A profile with a missing source won't partially activate. If there's no lock, use the initial path or a valid profile instead of `--from-lock`. Don't patch generated files or locks.

**Remove from a project:** Use the [host's Remove command](../README.md#compose-in-a-project) with `--uninstall design-exploration`, not a path or profile name. Check the remaining set in the preview, approve the removal and start a fresh conversation. The last removal clears that target's lock and restores base behavior. It doesn't edit the shared profile: activating a profile that still lists the overlay can bring it back.

## Verify the checkout locally

These checks are for the overlay repository, not the consuming project. Use Python 3.11+ and a local [System2 1.4.2 checkout](https://github.com/DeliberateCode/System2/tree/782c8061a1b3661bb94438700c9adc18349e5a76). The tests look in `../System2` by default. If it lives elsewhere, set `SYSTEM2_ROOT` to that checkout's absolute root, not its `plugin/` directory.

```sh
python3 scripts/sync_version.py --check
make test
```

The version check compares `VERSION` with the manifest. The tests use temporary projects, source copies and home directories to check preview, apply, doctor, changed-source refresh and removal on all three targets. They check the generated gate and approval text as well as the overlay instructions:

- Claude Code uses `.system2/claude-code/orchestrator.md` and a scoped `.claude/agents/design-explorer.md` declaring only `Read`, `Glob` and `Grep`.
- Codex loads the workflow from `.system2/codex/skills/system2/SKILL.md`; Pi uses `.system2/pi/.pi/prompts/system2.md`. Both use generated role skills. The explorer's read-only instructions survive, but its native tool declaration does not carry over.

This verifies what the compilers deliver. It does not demonstrate live delegation, isolation or compliance. Host permissions remain authoritative.
