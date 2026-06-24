#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

BIN_DIR="$PROJECT_DIR/bin"

echo "Cleaning TaskList project..."
echo ""

cd "$PROJECT_DIR"

# Remove compiled output
rm -rf "$BIN_DIR"

# Remove jars
rm -f "$PROJECT_DIR/TaskList.jar"
rm -f "$PROJECT_DIR/TaskListDailyJob.jar"

# Optional: remove logs
rm -rf "$PROJECT_DIR/logs"

# Remove macOS metadata
find "$PROJECT_DIR" -name ".DS_Store" -delete

echo "Clean completed."