#!/bin/bash

set -e

DATA_DIR="$HOME/.tasklist"
PLIST="$HOME/Library/LaunchAgents/com.tasklist.dailyjob.plist"

echo "WARNING: This will delete all TaskList user data."
echo ""

read -p "Type YES to continue: " CONFIRM

if [[ "$CONFIRM" != "YES" ]]; then
    echo ""
    echo "Reset cancelled."
    exit 0
fi

echo ""
echo "Resetting TaskList..."
echo ""

# Stop scheduler if installed
launchctl unload "$PLIST" 2>/dev/null || true

# Remove scheduler plist
rm -f "$PLIST"

# Remove all user data
rm -rf "$DATA_DIR"

# Recreate required directories
mkdir -p "$DATA_DIR"
mkdir -p "$DATA_DIR/logs"

echo ""
echo "TaskList reset completed."