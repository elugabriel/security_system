import threading
import time
from flask import Flask, render_template, Response, jsonify
import cv2
import numpy as np

# Adjust sys.path to find modules from parent directory
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.database_manager import DatabaseManager
from modules.utils import logger

app = Flask(__name__, template_folder='templates', static_folder='static')
db_manager = DatabaseManager()

# Global variables for camera feeds
last_face_frame = None
last_plate_frame = None
output_frame_lock = threading.Lock()

def update_camera_feed(frame_type, frame):
    global last_face_frame, last_plate_frame
    with output_frame_lock:
        if frame_type == 'face':
            last_face_frame = frame
        elif frame_type == 'plate':
            last_plate_frame = frame

def generate_feed(frame_type):
    global last_face_frame, last_plate_frame
    while True:
        with output_frame_lock:
            if frame_type == 'face' and last_face_frame is not None:
                ret, jpeg = cv2.imencode('.jpg', last_face_frame)
                if ret:
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')
            elif frame_type == 'plate' and last_plate_frame is not None:
                ret, jpeg = cv2.imencode('.jpg', last_plate_frame)
                if ret:
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')
            else:
                # Provide a blank image if no frame is available
                blank_frame = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.putText(blank_frame, f"No {frame_type} feed", (100, 240),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                ret, jpeg = cv2.imencode('.jpg', blank_frame)
                if ret:
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')
        time.sleep(0.05) # Adjust sleep for desired refresh rate

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/face_feed')
def face_feed():
    return Response(generate_feed('face'), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/plate_feed')
def plate_feed():
    return Response(generate_feed('plate'), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/logs')
def get_logs():
    logs = db_manager.get_log_entries(limit=50) # Get latest 50 logs
    # Convert logs (list of tuples) to list of dictionaries for easier handling in JS
    log_dicts = []
    for log in logs:
        log_dicts.append({
            "id": log[0], "timestamp": log[1], "type": log[2], "event": log[3],
            "face_name": log[4], "plate_number": log[5], "national_id": log[6],
            "vehicle_make": log[7], "confidence": f"{log[8]:.2f}" if log[8] else "N/A",
            "image_path": log[9], "is_alert": "🔴 ALERT" if log[10] else ""
        })
    return jsonify(log_dicts)

@app.route('/national_database')
def national_db_view():
    persons = db_manager.get_national_persons_for_dashboard()
    return render_template('national_db.html', persons=persons)

@app.route('/vehicle_database')
def vehicle_db_view():
    vehicles = db_manager.get_all_vehicles_for_dashboard()
    return render_template('vehicle_db.html', vehicles=vehicles)

def run_dashboard():
    logger.info("Starting Flask dashboard on http://0.0.0.0:5000")
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False) # use_reloader=False is crucial for threading