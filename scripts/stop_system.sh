#!/bin/bash
echo "Stopping Smart Security System..."

# Find and kill main.py (and its child Flask processes)
pkill -f "python3 main.py"
pkill -f "flask run" # In case flask runs independently

echo "System processes stopped."