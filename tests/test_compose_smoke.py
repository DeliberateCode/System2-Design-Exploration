"""Check the portable overlay through System2's shipped compiler CLIs, not live agents."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SYSTEM2 = Path(os.environ.get("SYSTEM2_ROOT", ROOT.parent / "System2")).resolve()
PLUGIN = ROOT / "plugin"
NAME = "design-exploration"
GATE = "contributions/orchestrator/gate3.md"
EXPLORER = "agents/design-explorer.md"
ARCHITECT = "contributions/agents/design-architect.md"
WORKFLOWS = {
    "claude-code": ".system2/claude-code/orchestrator.md",
    "codex": ".system2/codex/skills/system2/SKILL.md",
    "pi": ".system2/pi/.pi/prompts/system2.md",
}
SKILLS = {"codex": ".system2/codex/skills", "pi": ".system2/pi/.pi/skills"}
CLAUDE_AGENT = ".claude/agents/design-explorer.md"
CACHE = f".system2/overlays/{NAME}"
DIR = "directory"


def read_text(path):
    return path.read_text(encoding="utf-8")


def compact(text):
    return " ".join(text.split())


def compact_text(path):
    return compact(read_text(path))


def snapshot(root):
    return {p: DIR if p.is_dir() else (p.stat().st_mtime_ns, p.read_bytes())
            for p in root.rglob("*")}


class CompositionTest(unittest.TestCase):
    def native_explorer(self, path):
        prefix, header, body = read_text(path).split("---", 2)
        self.assertFalse(prefix.strip())
        self.assertEqual(re.findall(r"(?m)^name:\s*(\S+)\s*$", header), ["design-explorer"])
        self.assertRegex(header, r"(?m)^description:[ \t]*\S")
        tools, = re.findall(r"(?m)^tools:(.*)", header)
        self.assertCountEqual([tool.strip() for tool in tools.split(",")], ["Read", "Glob", "Grep"])
        return compact(header), compact(body)

    def test_package(self):
        manifest = json.loads(read_text(PLUGIN / "system2.overlay.json"))
        self.assertEqual(manifest["version"], read_text(ROOT / "VERSION").strip())
        c = manifest["contributions"]
        explorer, = c["auxiliary_agents"]
        self.assertIn("read-only", explorer["role"].lower())
        # Python dict equality alone accepts 0 and 1 in place of JSON booleans.
        self.assertIs(explorer["pipeline"], False)
        self.assertIs(c["agents"]["design-architect"]["prompt_sections"]["design_constraints"][0]["inline"], True)
        gate = {"id": "design-exploration-consult", "phase": "pre-delegation", "content_file": GATE}
        synthesis = {"id": "design-exploration-synthesis", "content_file": ARCHITECT, "inline": True}
        self.assertEqual(manifest, {
            "name": NAME, "version": "0.1.0", "schema_version": "1.0.0",
            "description": "Optional divergent architecture exploration before System2 Gate 3.",
            "contributions": {
                "orchestrator": {"gates": {"3": {"consultation": [gate]}}},
                "auxiliary_agents": [{
                    "name": "design-explorer", "role": explorer["role"], "pipeline": False,
                    "delegation_policy": "orchestrator_optional", "agent_file": EXPLORER,
                }],
                "agents": {"design-architect": {"prompt_sections": {"design_constraints": [synthesis]}}},
            },
        })
        _, body = self.native_explorer(PLUGIN / EXPLORER)
        self.assertIn("read-only", body)
        self.assertRegex(body, r"must never create, edit, delete, rename,? or format files\b")
        self.assertIn("exactly one advisory candidate", body)
        self.assertIn("at least two plausible architectures", compact_text(PLUGIN / GATE))
        self.assertIn("Only the user can approve Gate 3.", compact_text(PLUGIN / ARCHITECT))

    def cli(self, target, verb, *args):
        if target == "claude-code":
            base = SYSTEM2 / "plugin"
            cmd = [base / "scripts/composer.py", "--base", base, "--project", self.project]
            if verb != "compile":
                cmd.append("--" + verb)
        else:
            cmd = [SYSTEM2 / "distributions" / target / "compiler/run.py", verb]
            if verb == "uninstall":
                cmd.append("--name")
        result = subprocess.run(
            [sys.executable, "-ISB", *cmd, *args, "--format", "json"], cwd=self.project,
            env={**os.environ, "HOME": str(self.home), "SYSTEM2_USE_BUNDLE": "1"},
            capture_output=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        if verb == "doctor":
            self.assertEqual(data["status"], "current" if target == "claude-code" else "ok")
        if verb in ("compile", "from-lock"):
            report = data["report"]
            self.assertEqual(report["contributions_applied"], {
                "orchestrator.gates.3.consultation": ["design-exploration-consult"],
                "agents.design-architect.prompt_sections.design_constraints": ["design-exploration-synthesis"],
                "auxiliary_agents": ["design-explorer"],
            })
            self.assertEqual(report["deferred"], {})
            self.assertEqual(report["validation_warnings"], [])
            self.assertEqual(report["injection_warnings"], [])
            self.assertNotRegex(result.stderr, r"(?i)defer|does not apply")

    def change(self, target, verb, *args):
        before = snapshot(self.root)
        self.cli(target, verb, *args, "--dry-run")
        self.assertEqual(snapshot(self.root), before)
        self.cli(target, verb, *args)
        after = snapshot(self.root)

        # Only this target may change. Include caller files, peers, HOME and the source copies.
        workspace = self.project / ".system2" / target
        owned = [workspace]
        if target == "claude-code":
            owned.extend([self.project / CLAUDE_AGENT, self.project / CACHE,
                          self.project / "spec/overlay-manifest.lock"])
        parents = {base.parent for base in owned}
        for path in before.keys() | after.keys():
            if not any(path.is_relative_to(base) for base in owned):
                # Only the shared parents of generated paths may appear or disappear.
                missing = DIR if path in parents else None
                self.assertEqual(after.get(path, missing), before.get(path, missing), path)
            elif verb == "uninstall" and path in after:
                # Existing empty workspace directories may remain, but not cache or lock paths.
                self.assertTrue(path.is_relative_to(workspace), path)
                self.assertEqual((before.get(path), after[path]), (DIR, DIR), path)

    def check_guidance(self, target, source):
        workflow = read_text(self.project / WORKFLOWS[target])
        gates = re.findall(r"(?m)^- Gate \d+\b.*", workflow)
        self.assertEqual(gates, [
            "- Gate 0 (scope): confirm goal, constraints, and definition of done",
            "- Gate 1 (context): approve spec/context.md",
            "- Gate 2 (requirements): approve spec/requirements.md",
            "- Gate 3 (design): approve spec/design.md",
            "- Gate 4 (tasks): approve spec/tasks.md",
            "- Gate 5 (ship): approve final diff summary and risk checklist",
        ])
        approval = "Quality gates. Pause for explicit user approval at each gate unless the user says to skip gates."
        if target != "claude-code":
            approval = "Approval rule: " + approval
        self.assertIn(approval, compact(workflow))
        gate3 = workflow.split(gates[3], 1)[1].split(gates[4], 1)[0]
        self.assertNotRegex(gate3, r"(?m)^[-+*]\s", "Unexpected top-level item inside Gate 3")
        self.assertIn("consultation (pre-delegation)", gate3)
        self.assertIn(compact_text(source / GATE), compact(gate3))

        _, body = self.native_explorer(source / EXPLORER)
        synthesis = compact_text(source / ARCHITECT)
        if target == "claude-code":
            self.assertIn(CLAUDE_AGENT, workflow)
            header, agent = self.native_explorer(self.project / CLAUDE_AGENT)
            scope = "only during an active System2 workflow or when explicitly requested"
            self.assertIn(scope, header)
            self.assertIn(scope, agent)
            self.assertIn(f"### design-architect - **design_constraints** (from {NAME}): {synthesis}",
                          compact(workflow))
        else:
            explorer = f"{SKILLS[target]}/system2-role-design-explorer/SKILL.md"
            architect = f"{SKILLS[target]}/system2-role-design-architect/SKILL.md"
            self.assertIn(explorer, workflow)
            self.assertIn(architect, workflow)
            skill = read_text(self.project / explorer)
            self.assertNotRegex(skill, r"(?m)^\s*tools:")
            agent = compact(skill)
            self.assertIn(f"## Overlay guidance: design_constraints {synthesis}",
                          compact_text(self.project / architect))
        self.assertIn(body, agent)

    def test_lifecycles(self):
        for existing in (False, True):
            with self.subTest(caller_instructions=existing), TemporaryDirectory(prefix="overlay test ") as tmp:
                self.root = Path(tmp).resolve()
                self.project = self.root / "project"
                self.home = self.root / "home"
                self.project.mkdir()
                self.home.mkdir()
                caller = {".mcp.json": "{}", ".claude/settings.json": "{}", ".pi/settings.json": "{}",
                          ".codex/config.toml": "# Caller settings"}
                if existing:
                    caller.update({"AGENTS.md": "Caller agents", "CLAUDE.md": "Caller Claude"})
                for path, content in caller.items():
                    dest = self.project / path
                    dest.parent.mkdir(exist_ok=True)
                    dest.write_text(content, encoding="utf-8")

                applied = []
                for target in WORKFLOWS:
                    with self.subTest(target=target):
                        source = shutil.copytree(PLUGIN, self.root / target)
                        self.change(target, "compile", "--overlays", source)
                        self.check_guidance(target, source)
                        before = snapshot(self.root)
                        self.cli(target, "doctor")
                        self.assertEqual(snapshot(self.root), before)
                        for path in (GATE, EXPLORER, ARCHITECT):
                            with (source / path).open("a", encoding="utf-8") as f:
                                f.write(f"\nRefresh check for {target}: {path}.\n")
                        self.change(target, "from-lock")
                        self.check_guidance(target, source)
                        applied.append(target)

                # Remove only after all hosts are installed to check isolation.
                for target in applied:
                    with self.subTest(uninstall=target):
                        self.change(target, "uninstall", NAME)


if __name__ == "__main__":
    unittest.main()
