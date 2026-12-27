#!/bin/bash
set -e

# Paths
SOURCE_DIR="/git/kun-zero"
TARGET_DIR="/kun-zero"

# Copy repository files if run_ui.py is missing in /kun-zero (if the volume is mounted)
if [ ! -f "$TARGET_DIR/run_ui.py" ]; then
    echo "Copying files from $SOURCE_DIR to $TARGET_DIR..."
    cp -rn --no-preserve=ownership,mode "$SOURCE_DIR/." "$TARGET_DIR"
fi