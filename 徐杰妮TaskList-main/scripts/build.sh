#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

BIN_DIR="$PROJECT_DIR/bin"

echo "Building TaskList..."
echo ""

cd "$PROJECT_DIR"

# Clean old build
sudo rm -rf "$BIN_DIR"

# Recreate bin
sudo mkdir -p "$BIN_DIR"

# Compile
find src -name "*.java" > sources.txt
javac -d "$BIN_DIR" @sources.txt
rm sources.txt

# Build main jar
jar cfe TaskList.jar TaskList.Main -C "$BIN_DIR" .

# Build scheduler jar
jar cfe TaskListDailyJob.jar TaskList.DailyJob -C "$BIN_DIR" .

echo ""
echo "Build completed."