#!/bin/bash
# Startup script for JARVIS AGI Complete System

echo "=========================================================="
echo "    🚀 STARTING JARVIS AGI (PRODUCTION MODE) 🚀           "
echo "=========================================================="

cd "$(dirname "$0")"

# Check if Ollama is running, and start it if it isn't
if ! pgrep -x "ollama" > /dev/null; then
    echo "[!] Ollama is not running. Starting in background..."
    ollama serve >/dev/null 2>&1 &
    sleep 3
fi

# Run the AGI launcher with the correct virtual environment!
if [ -f "./venv_fresh/bin/python" ]; then
    ./venv_fresh/bin/python jarvis_agi.py
else
    python3 jarvis_agi.py
fi
