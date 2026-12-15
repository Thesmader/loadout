#!/usr/bin/env bash
# Usage: extract-prompts.sh <transcript-dir> [since YYYY-MM-DD] [until YYYY-MM-DD]
set -euo pipefail
dir="$1"; since="${2:-0000-00-00}"; until="${3:-9999-99-99}"
for f in $(ls -tr "$dir"/*.jsonl 2>/dev/null); do
  out=$(jq -r --arg s "$since" --arg u "$until" '
    select(.type == "user" and (.isMeta | not) and (.isSidechain | not))
    | select(.timestamp[0:10] >= $s and .timestamp[0:10] <= $u)
    | (.message.content | if type == "string" then . else (map(select(.type == "text") | .text) | join("\n")) end) as $c
    | select($c != "" and ($c | test("^<(local-command|command-name|command-message|system-reminder|task-notification|bash-)") | not))
    | "[\(.timestamp[0:16])] \($c | .[0:1500])"' "$f" 2>/dev/null || true)
  if [ -n "$out" ]; then printf '## %s\n%s\n\n' "$(basename "$f" .jsonl)" "$out"; fi
done
