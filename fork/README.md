# Fork Defaults

This fork tracks [yzhao062/anywhere-agents](https://github.com/yzhao062/anywhere-agents) and changes only the address that bootstrap downloads from. Models, effort, environment, permissions, attribution and the `autoUpdates` repair follow upstream.

`fork/sync_upstream.sh` merges upstream, reapplies `fork/apply_overlay.py` and pushes. It stops without pushing if upstream changes hooks or the status line, or if a default pack starts to ship hooks or permissions. After reviewing such a change, merge it by hand and run `apply_overlay.py --approve` on the upstream files.

Install with this fork's `bootstrap/bootstrap.sh`. The published `anywhere-agents` CLI downloads the script from the original project.
