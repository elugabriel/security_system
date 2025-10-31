#!/bin/bash
echo "Starting Smart Security System..."

# Activate virtual environment
source venv/bin/activate

# Run main.py, which also starts the Flask dashboard in a separate thread
python3 main.py &
MAIN_PID=$!

echo "System main process started with PID: $MAIN_PID"
echo "Dashboard will be available at http://<Your_Pi_IP>:5000"
echo "To stop the system, run: ./scripts/stop_system.sh"

wait $MAIN_PID # Keep script running while main.py is active