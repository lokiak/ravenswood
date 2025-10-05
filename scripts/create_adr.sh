#!/bin/bash
# Create a new Architecture Decision Record (ADR)
#
# Usage:
#   ./scripts/create_adr.sh "Title of Decision"

set -e

if [ -z "$1" ]; then
    echo "Usage: $0 'Title of Decision'"
    exit 1
fi

TITLE="$1"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
ADR_DIR="$PROJECT_ROOT/docs/decisions"

# Get next ADR number
NEXT_NUM=$(find "$ADR_DIR" -name "[0-9][0-9][0-9][0-9]-*.md" 2>/dev/null | wc -l | tr -d ' ')
NEXT_NUM=$((NEXT_NUM + 1))

# Create filename from title
FILENAME=$(printf "%04d-%s.md" "$NEXT_NUM" "$(echo "$TITLE" | tr '[:upper:]' '[:lower:]' | tr ' ' '-' | tr -cd '[:alnum:]-')")
FILEPATH="$ADR_DIR/$FILENAME"

# Copy template
if [ ! -f "$ADR_DIR/template.md" ]; then
    echo "Error: Template not found at $ADR_DIR/template.md"
    exit 1
fi

cp "$ADR_DIR/template.md" "$FILEPATH"

# Replace placeholders
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    sed -i '' "s/ADR-XXXX/ADR-$(printf "%04d" "$NEXT_NUM")/" "$FILEPATH"
    sed -i '' "s/\[Title\]/$TITLE/" "$FILEPATH"
    sed -i '' "s/YYYY-MM-DD/$(date +%Y-%m-%d)/" "$FILEPATH"
else
    # Linux
    sed -i "s/ADR-XXXX/ADR-$(printf "%04d" "$NEXT_NUM")/" "$FILEPATH"
    sed -i "s/\[Title\]/$TITLE/" "$FILEPATH"
    sed -i "s/YYYY-MM-DD/$(date +%Y-%m-%d)/" "$FILEPATH"
fi

echo "Created: $FILEPATH"

# Open in editor if available
if [ -n "$EDITOR" ]; then
    $EDITOR "$FILEPATH"
elif command -v code &> /dev/null; then
    code "$FILEPATH"
elif command -v nano &> /dev/null; then
    nano "$FILEPATH"
else
    echo "Edit the file manually: $FILEPATH"
fi
