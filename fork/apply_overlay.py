#!/usr/bin/env python3
"""Reapply this fork's one change, its own fetch address, on pristine upstream files.

Run through sync_upstream.sh, which restores the upstream copy of every file in
FILES first. Models, effort, environment and permissions follow upstream. Exits 3
when upstream changed hooks or the status line, since those run commands on the
machine, or when a default pack starts to ship hooks or permissions. Use
--approve after reviewing such a change to record the new values.
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
UPSTREAM = "yzhao062/anywhere-agents"
FORK = "xxyyffyeah/anywhere-agents"
APPROVED = ROOT / "fork" / "approved-settings.json"
FILES = [
    "user/settings.json", ".claude/settings.json", "AGENTS.md",
    "bootstrap/bootstrap.sh", "bootstrap/bootstrap.ps1",
]


def swap(rel, old, new, count):
    path = ROOT / rel
    text = path.read_bytes().decode("utf-8")
    if text.count(old) != count:
        sys.exit(f"overlay: expected {count} match(es) in {rel}, found {text.count(old)}: {old!r}")
    path.write_bytes(text.replace(old, new).encode("utf-8"))


def main():
    if sys.argv[1:] == ["--files"]:
        print("\n".join(FILES))
        return

    settings = json.loads((ROOT / "user/settings.json").read_text(encoding="utf-8"))
    commands = {key: settings[key] for key in ("hooks", "statusLine")}
    if "--approve" in sys.argv:
        APPROVED.write_text(json.dumps(commands, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    elif json.loads(APPROVED.read_text(encoding="utf-8")) != commands:
        print("overlay: upstream changed hooks or statusLine; review needed", file=sys.stderr)
        sys.exit(3)
    packs = (ROOT / "bootstrap/packs.yaml").read_text(encoding="utf-8")
    if "- kind: permission" in packs or "- kind: hook" in packs:
        print("overlay: a default pack now ships permissions or hooks; review needed", file=sys.stderr)
        sys.exit(3)

    # Fetch from this fork.
    raw = "https://raw.githubusercontent.com/%s/main/bootstrap/"
    swap("AGENTS.md", raw % UPSTREAM, raw % FORK, 2)
    swap("bootstrap/bootstrap.sh", "${UPSTREAM:-%s}" % UPSTREAM, "${UPSTREAM:-%s}" % FORK, 1)
    swap("bootstrap/bootstrap.ps1", "$Upstream = '%s'" % UPSTREAM, "$Upstream = '%s'" % FORK, 1)

    subprocess.run([sys.executable, "scripts/generate_agent_configs.py", "--root", ".", "--quiet"],
                   cwd=ROOT, check=True)


main()
