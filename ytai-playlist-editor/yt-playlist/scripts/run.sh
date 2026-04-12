#!/bin/bash
# YouTube Playlist Organizer - Run Script
# This script ensures the correct working directory and Python environment

set -e

# Get the directory where this script lives
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Change to project directory
cd "$PROJECT_DIR"

# Check for Python
if command -v python3 &>/dev/null; then
	PYTHON=python3
elif command -v python &>/dev/null; then
	PYTHON=python
else
	echo "Error: Python not found"
	exit 1
fi

# Check for required packages
$PYTHON -c "import google.oauth2" 2>/dev/null || {
	echo "Installing required packages..."
	pip install -r requirements.txt
}

# Run the main script with any provided arguments
exec $PYTHON src/main.py "$@"
