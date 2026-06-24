#!/bin/bash
set -e

# Get project root directory
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo "Project dir:"
echo "$PROJECT_DIR"

# Create logs
sudo mkdir -p "$PROJECT_DIR/logs"

# LaunchAgents
LAUNCH_DIR="$HOME/Library/LaunchAgents"

sudo mkdir -p "$LAUNCH_DIR"

# plist target location
PLIST="$LAUNCH_DIR/com.tasklist.dailyjob.plist"

# Replace template with actual path
sed "s|__PROJECT_DIR__|$PROJECT_DIR|g" \
"$PROJECT_DIR/scripts/com.tasklist.dailyjob.plist.template" \
> "$PLIST"

# reload
launchctl unload "$PLIST" 2>/dev/null

launchctl load "$PLIST"

echo "TaskList scheduler installed."