#!/bin/bash
#
# format-touched.sh - the REACT hook. After every Edit/Write, the touched
# TypeScript file comes out lint-fixed. The event guarantees what a rule can
# only ask.
#
# Formatting is a courtesy, never a blocker: this hook always exits 0.
# Even if it wanted to complain, PostToolUse cannot block - the tool has
# already run. exit 2 there only shows stderr to the agent.

set -uo pipefail

INPUT=$(cat)
FILE=$(printf '%s' "$INPUT" | sed -n 's/.*"file_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')

[ -n "$FILE" ] || exit 0
case "$FILE" in
  *.py) ;;
  *) exit 0 ;;
esac

# CHANGE THIS to your project's formatter. Wired for a Python project:
# ruff format + safe autofixes, run through uvx so nothing is installed on the
# host. Skips silently if uvx is not available.
command -v uvx >/dev/null 2>&1 || exit 0
cd "$CLAUDE_PROJECT_DIR" 2>/dev/null || exit 0

# A real, checkable log line every time this actually fires - the hook has
# no other visible trace (always exits 0, no output to the agent), and
# "the file happens to be formatted" is circumstantial, not proof.
mkdir -p "$CLAUDE_PROJECT_DIR/.claude/hooks/.react-log"
echo "$(date '+%Y-%m-%d %H:%M:%S') formatted: $FILE" >> "$CLAUDE_PROJECT_DIR/.claude/hooks/.react-log/format-touched.log"

uvx ruff format "$FILE" >/dev/null 2>&1
uvx ruff check --fix "$FILE" >/dev/null 2>&1

exit 0
