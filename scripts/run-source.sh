#!/bin/bash
# Universal run script for PlaylistAI
# Auto-detects platform and runs appropriate version

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
PLATFORM=$(uname -s)

case "$PLATFORM" in
    Darwin)
        echo "Running on macOS..."
        bash "$PROJECT_DIR/run-source-mac.sh" "$@"
        ;;
    Linux)
        echo "Running on Linux..."
        bash "$PROJECT_DIR/run-source-linux.sh" "$@"
        ;;
    CYGWIN*|MINGW32*|MSYS*|MINGW*)
        echo "Running on Windows..."
        cmd.exe /c "$PROJECT_DIR/run-source-windows.bat" "$@"
        ;;
    *)
        echo "Unknown platform: $PLATFORM, trying Linux version..."
        bash "$PROJECT_DIR/run-source-linux.sh" "$@"
        ;;
esac
