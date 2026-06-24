#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

INSTALL_DIR="/usr/local/lib/tasklist"

echo "========================================="
echo "Installing TaskList..."
echo "========================================="
echo ""

# Build project first
if [[ -f "$PROJECT_DIR/scripts/build.sh" ]]; then
    "$PROJECT_DIR/scripts/build.sh"
else
    echo "Error: build.sh not found"
    exit 1
fi

# Create install directory
sudo mkdir -p "$INSTALL_DIR"

# Copy jars
sudo cp "$PROJECT_DIR/TaskList.jar" "$INSTALL_DIR/"
sudo cp "$PROJECT_DIR/TaskListDailyJob.jar" "$INSTALL_DIR/"
sudo cp -r "$PROJECT_DIR/scripts" "$INSTALL_DIR/"

# Create global tl command
sudo cp "$PROJECT_DIR/scripts/tl" /usr/local/bin/tl

# Make executable
sudo chmod +x /usr/local/bin/tl

echo ""
echo "========================================="
echo "Installation complete!"
echo ""
echo "You can now run:"
echo "  tl"
echo "========================================="