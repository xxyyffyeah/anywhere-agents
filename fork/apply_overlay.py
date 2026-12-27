#!/usr/bin/env python3
"""Reapply this fork's defaults on top of pristine upstream files.

Run through sync_upstream.sh, which restores the upstream copy of every file in
FILES first. Exits 3 when upstream changed hooks, ask rules, or the status line,
so a person reviews that change before it reaches a machine. Use --approve after
that review to record the new values.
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


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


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

    # User settings: keep hooks, ask rules and the status line. Leave models,
    # effort, advisor, env and allow rules to each machine.
    upstream = load("user/settings.json")
    shared = {
        "permissions": {"ask": upstream["permissions"]["ask"]},
        "hooks": upstream["hooks"],
        "statusLine": upstream["statusLine"],
    }
    if "--approve" in sys.argv:
        dump(APPROVED, shared)
    elif json.loads(APPROVED.read_text(encoding="utf-8")) != shared:
        print("overlay: upstream changed hooks, ask rules or statusLine; review needed", file=sys.stderr)
        sys.exit(3)
    packs = (ROOT / "bootstrap/packs.yaml").read_text(encoding="utf-8")
    if "- kind: permission" in packs or "- kind: hook" in packs:
        print("overlay: a default pack now ships permissions or hooks; review needed", file=sys.stderr)
        sys.exit(3)
    dump(ROOT / "user/settings.json", shared)

    # Project settings: no shared allow rules or attribution override.
    dump(ROOT / ".claude/settings.json",
         {"$schema": "https://json.schemastore.org/claude-code-settings.json"})

    # Fetch from this fork.
    raw = "https://raw.githubusercontent.com/%s/main/bootstrap/"
    swap("AGENTS.md", raw % UPSTREAM, raw % FORK, 2)
    swap("bootstrap/bootstrap.sh", "${UPSTREAM:-%s}" % UPSTREAM, "${UPSTREAM:-%s}" % FORK, 1)
    swap("bootstrap/bootstrap.ps1", "$Upstream = '%s'" % UPSTREAM, "$Upstream = '%s'" % FORK, 1)

    # Leave Codex and Antigravity models and Claude Code's updater alone.
    swap("bootstrap/bootstrap.sh", '"${AGENT_MODELS_SYNC:-}"', '"${AGENT_MODELS_SYNC:-off}"', 1)
    swap("bootstrap/bootstrap.sh", "if d.get('autoUpdates') is False:",
         "if False:  # fork: keep the machine's autoUpdates choice", 1)

    subprocess.run([sys.executable, "scripts/generate_agent_configs.py", "--root", ".", "--quiet"],
                   cwd=ROOT, check=True)


main()
