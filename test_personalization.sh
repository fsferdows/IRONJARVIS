#!/bin/bash
# Quick test of JARVIS with personalization features

echo "🤖 Testing JARVIS with Personalization..."
echo "=========================================="

cd "/Users/user/Desktop/Jarvis 2"

# Run JARVIS with test commands
cat << 'EOF' | /Users/user/Desktop/Jarvis\ 2/.venv/bin/python jarvis.py 2>&1 &
open whatsapp
open telegram
send whatsapp to mom: hi
play jazz
what time is it
show my profile
quit
EOF

# Wait a bit for output
sleep 3
pkill -f "python jarvis.py" 2>/dev/null || true

echo ""
echo "✅ Test complete!"
