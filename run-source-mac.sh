#!/bin/bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Running PlaylistAI from source (macOS) ==="

# Set up venv if needed
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

# Install deps from the v2 engine requirements
pip install -r ytai-playlist-editor/yt-playlist/requirements.txt -q

# Run the v2 CLI, passing all args through
python ytai-playlist-editor/yt-playlist/src/main.py "$@"
