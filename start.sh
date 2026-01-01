#!/bin/bash

# Check if a Python file argument was provided
if [ $# -eq 0 ]; then
    echo "Error: Please provide a Python file as an argument"
    echo "Usage: ./start.sh <python_file.py>"
    exit 1
fi

PYTHON_FILE="$1"

# Check if the file exists
if [ ! -f "$PYTHON_FILE" ]; then
    echo "Error: File '$PYTHON_FILE' not found"
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

# Start ocp-viewer in the background, logging output
echo "Starting ocp-viewer..."
python3 -m ocp_vscode > ocp-viewer.log 2>&1 &
OCP_PID=$!

# Function to cleanup background processes
cleanup() {
    echo -e "\nStopping processes..."
    kill $OCP_PID 2>/dev/null
    kill $FSWATCH_PID 2>/dev/null
    exit 0
}

# Trap SIGINT (Ctrl+C) and call cleanup
trap cleanup SIGINT

# Give ocp-viewer a moment to start
sleep 1

# Watch for file changes and run Python file
echo "Watching $PYTHON_FILE for changes..."
echo "Press Ctrl+C to stop"
echo "Open http://localhost:3939/viewer in a browser"
fswatch -o "$PYTHON_FILE" | xargs -n1 -I{} python3 "$PYTHON_FILE" &
FSWATCH_PID=$!

# Wait for background processes
wait
