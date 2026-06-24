#!/bin/bash

PLIST="$HOME/Library/LaunchAgents/com.tasklist.dailyjob.plist"

echo "Removing TaskList scheduler..."
echo ""

# Stop scheduled job
launchctl bootout gui/$(id -u) "$PLIST"

# Remove plist file
rm -f "$PLIST"

echo "Scheduler removed."