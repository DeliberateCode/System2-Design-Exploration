"""Check the portable overlay version against VERSION."""

import json
import sys
from pathlib import Path

if sys.argv[1:] != ["--check"]:
    sys.exit("Usage: python3 scripts/sync_version.py --check")

root = Path(__file__).resolve().parent.parent
expected = (root / "VERSION").read_text(encoding="utf-8").strip()
manifest = root / "plugin" / "system2.overlay.json"
actual = json.loads(manifest.read_text(encoding="utf-8"))["version"]
if actual != expected:
    sys.exit(f"Version mismatch: plugin/system2.overlay.json has {actual!r}, VERSION has {expected!r}.")

print(f"OK: plugin/system2.overlay.json matches VERSION ({expected}).")
