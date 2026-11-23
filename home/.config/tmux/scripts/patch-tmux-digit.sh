#!/usr/bin/env bash
# Make upstream tmux-digit safe to source repeatedly (including via tpack).
set -euo pipefail

python3 - <<'PY'
from pathlib import Path

roots = [Path.home() / '.config/tmux/plugins', Path.home() / '.tmux/plugins']
for root in roots:
    for plugin in root.glob('tmux-digit*/digit.tmux'):
        source = plugin.read_text()
        # Generated formats must not contain the #I/#S tokens that the plugin
        # replaces on its next load. Long-form tmux variables are equivalent.
        old = 'echo -n "#{?#{==:#$name,$i},$digit,}"'
        new = ('case "$name" in\n'
               '\t\t\tS) echo -n "#{?#{==:#{session_name},$i},$digit,}" ;;\n'
               '\t\t\tI) echo -n "#{?#{==:#{window_index},$i},$digit,}" ;;\n'
               '\t\tesac')
        if old in source:
            plugin.write_text(source.replace(old, new))
PY
