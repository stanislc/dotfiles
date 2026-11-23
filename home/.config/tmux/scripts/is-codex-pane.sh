#!/usr/bin/env bash
# Codex can appear as either its native executable or its npm Node launcher.
case "${1:-}" in
  codex) exit 0 ;;
  node|nodejs)
    # Restrict matching to foreground processes on this pane's terminal.
    ps -t "${2:-}" -o stat=,args= 2>/dev/null | awk '
      $1 ~ /\+/ && $0 ~ /(^|[[:space:]\/])codex([[:space:]]|$)/ { found = 1 }
      END { exit !found }
    '
    ;;
  *) exit 1 ;;
esac
