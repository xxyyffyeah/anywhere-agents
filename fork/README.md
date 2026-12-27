# Fork defaults

This fork tracks [yzhao062/anywhere-agents](https://github.com/yzhao062/anywhere-agents) and changes only its shared defaults.

- No shared `allow` rules in user or project settings. The `ask` rules, hooks and status line stay.
- No shared Claude Code model, effort, advisor or environment settings.
- Codex and Antigravity model sync is off unless `AGENT_MODELS_SYNC=on`.
- Bootstrap leaves the Claude Code `autoUpdates` value alone.
- Bootstrap URLs point to this fork.

`fork/sync_upstream.sh` merges upstream, reapplies `fork/apply_overlay.py` and pushes. It stops without pushing if upstream changes hooks, ask rules or the status line. After reviewing such a change, merge it by hand and run `apply_overlay.py --approve` on the upstream files.

Install with this fork's `bootstrap/bootstrap.sh`. The published `anywhere-agents` CLI downloads the script from the original project.
