#!/bin/bash
# JARVIS Launcher Script - Quick Start

set -e

echo "╔════════════════════════════════════════════════════════════════════════╗"
echo "║                         🚀 JARVIS LAUNCHER 🚀                          ║"
echo "╚════════════════════════════════════════════════════════════════════════╝"
echo ""

# Get directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check if venv_fresh exists
if [ ! -d "venv_fresh" ]; then
    echo "❌ Error: venv_fresh environment not found!"
    echo "Please ensure the venv_fresh virtual environment is present."
    exit 1
fi

echo "✅ Environment: venv_fresh"
echo "✅ Python: $(./venv_fresh/bin/python --version)"
echo "✅ Working directory: $SCRIPT_DIR"
echo ""

# Check for test mode
if [ "$1" = "--test" ]; then
    echo "🧪 Running in TEST mode..."
    echo ""
    ./venv_fresh/bin/python run_jarvis_test.py
    exit $?
fi

# Run JARVIS
echo "🎤 Starting JARVIS voice assistant..."
echo "💡 Tip: Say 'exit' or press Ctrl+C to quit"
echo ""

./venv_fresh/bin/python jarvis.py "$@"
