import threading
import time
import cv2
import os
import sys

# Adjust sys.path to find modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from modules.camera_setup import DualCamera
from modules.facial_recognition import FaceRecognitionSystem
from modules.plate_recognition import PlateRecognition
from modules.database_manager import DatabaseManager
from modules.alert_system import AlertSystem
from modules.utils import logger, get_timestamp_str, load_config
from dashboard.app import run_dashboard, update_camera_feed # Import the dashboard functions

def main():
    logger.info("🚀 Initializing Smart Security System...")

    db_manager = DatabaseManager()
    face_recognizer = FaceRecognitionSystem(db_manager)
    plate_recognizer = PlateRecognition()
    camera = DualCamera()
    alert_system = AlertSystem(db_manager)
    
    system_config = load_config("config/system_config.json")
    
    # Start dashboard in a background thread
    dashboard_thread = threading.Thread(target=run_dashboard, daemon=True)
    dashboard_thread.start()
    logger.info("Dashboard thread started.")

    # Start camera capture threads
    camera.start_capture_threads()

    logger.info("System operational. Monitoring initiated.")
    logger.info("Dashboard available at: http://<RASPBERRY_PI_IP>:5000")

    try:
        while True:
            face_frame, plate_frame = camera.capture_frames()

            if face_frame is not None:
                # Update dashboard feed
                update_camera_feed('face', face_frame)

                detections = face_recognizer.process_frame(face_frame)
                for det in detections:
                    alert_system.log_face_detection(det, face_frame.copy())
                    
                    # Optional: Draw bounding box and name on the frame for visual feedback
                    top, right, bottom, left = det["location"]
                    top *= 4; right *= 4; bottom *= 4; left *= 4 # Scale back for original frame size
                    cv2.rectangle(face_frame, (left, top), (right, bottom), (0, 255, 0) if det["status"] == "normal" else (0, 0, 255), 2)
                    cv2.putText(face_frame, f"{det['name']} ({det['status']})", (left + 6, bottom - 6),
                                cv2.FONT_HERSHEY_DUPLEX, 0.5, (255, 255, 255), 1)

            if plate_frame is not None:
                # Update dashboard feed
                update_camera_feed('plate', plate_frame)

                plates = plate_recognizer.detect_plate(plate_frame)
                for plate in plates:
                    alert_system.log_plate_detection(plate, plate_frame.copy())

                    # Optional: Draw bounding box and plate number
                    bbox = plate["bbox"]
                    pts = np.array(bbox, np.int32)
                    pts = pts.reshape((-1, 1, 2))
                    cv2.polylines(plate_frame, [pts], True, (0, 255, 255), 2)
                    cv2.putText(plate_frame, plate["plate_number"], (pts[0][0][0], pts[0][0][1] - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            time.sleep(0.1) # Small delay to control loop speed

    except KeyboardInterrupt:
        logger.info("System shutdown initiated by user.")
    except Exception as e:
        logger.error(f"An unhandled error occurred in main loop: {e}", exc_info=True)
    finally:
        camera.release()
        logger.info("System gracefully stopped.")

if __name__ == "__main__":
    # Ensure virtual environment is active
    if 'VIRTUAL_ENV' not in os.environ:
        logger.error("Virtual environment not active. Please activate it first: source venv/bin/activate")
        sys.exit(1)
    
    main()