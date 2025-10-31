import cv2
import time
import threading
from modules.utils import load_config, logger

class DualCamera:
    def __init__(self):
        self.config = load_config("config/camera_config.json")
        self.face_cam_idx = self.config["face_camera_index"]
        self.plate_cam_idx = self.config["plate_camera_index"]
        self.width = self.config["camera_resolution"]["width"]
        self.height = self.config["camera_resolution"]["height"]
        self.fps = self.config["camera_fps"]

        self.face_cap = None
        self.plate_cap = None
        self.face_frame = None
        self.plate_frame = None
        self.face_read_lock = threading.Lock()
        self.plate_read_lock = threading.Lock()
        self.face_thread = None
        self.plate_thread = None
        self.running = False

        self._init_cameras()

    def _init_cameras(self):
        logger.info(f"Initializing face camera (index: {self.face_cam_idx})...")
        self.face_cap = cv2.VideoCapture(self.face_cam_idx)
        if not self.face_cap.isOpened():
            logger.error(f"Failed to open face camera at index {self.face_cam_idx}")
            self.face_cap = None
        else:
            self.face_cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.face_cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self.face_cap.set(cv2.CAP_PROP_FPS, self.fps)
            logger.info(f"Face camera initialized: {self.width}x{self.height} @ {self.fps} FPS")

        logger.info(f"Initializing plate camera (index: {self.plate_cam_idx})...")
        self.plate_cap = cv2.VideoCapture(self.plate_cam_idx)
        if not self.plate_cap.isOpened():
            logger.error(f"Failed to open plate camera at index {self.plate_cam_idx}")
            self.plate_cap = None
        else:
            self.plate_cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.plate_cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self.plate_cap.set(cv2.CAP_PROP_FPS, self.fps)
            logger.info(f"Plate camera initialized: {self.width}x{self.height} @ {self.fps} FPS")

        if not self.face_cap and not self.plate_cap:
            logger.error("No cameras could be initialized. Please check connections and indices.")

    def _grab_face_frames(self):
        while self.running and self.face_cap:
            ret, frame = self.face_cap.read()
            if not ret:
                logger.warning("Failed to grab frame from face camera.")
                break
            with self.face_read_lock:
                self.face_frame = frame
            time.sleep(1/self.fps) # Control frame rate

    def _grab_plate_frames(self):
        while self.running and self.plate_cap:
            ret, frame = self.plate_cap.read()
            if not ret:
                logger.warning("Failed to grab frame from plate camera.")
                break
            with self.plate_read_lock:
                self.plate_frame = frame
            time.sleep(1/self.fps) # Control frame rate

    def start_capture_threads(self):
        self.running = True
        if self.face_cap:
            self.face_thread = threading.Thread(target=self._grab_face_frames, daemon=True)
            self.face_thread.start()
            logger.info("Face camera capture thread started.")
        if self.plate_cap:
            self.plate_thread = threading.Thread(target=self._grab_plate_frames, daemon=True)
            self.plate_thread.start()
            logger.info("Plate camera capture thread started.")

    def capture_frames(self):
        face_frame = None
        plate_frame = None
        if self.face_cap and self.face_thread and self.face_thread.is_alive():
            with self.face_read_lock:
                face_frame = self.face_frame
        
        if self.plate_cap and self.plate_thread and self.plate_thread.is_alive():
            with self.plate_read_lock:
                plate_frame = self.plate_frame
        
        return face_frame, plate_frame

    def release(self):
        self.running = False
        if self.face_cap:
            self.face_cap.release()
            logger.info("Face camera released.")
        if self.plate_cap:
            self.plate_cap.release()
            logger.info("Plate camera released.")
        if self.face_thread and self.face_thread.is_alive():
            self.face_thread.join(timeout=1) # Give thread a moment to shut down
        if self.plate_thread and self.plate_thread.is_alive():
            self.plate_thread.join(timeout=1)
        logger.info("DualCamera resources released.")

if __name__ == "__main__":
    # Example usage for testing
    cam = DualCamera()
    cam.start_capture_threads()

    try:
        while True:
            face_img, plate_img = cam.capture_frames()
            if face_img is not None:
                cv2.imshow("Face Camera", face_img)
            if plate_img is not None:
                cv2.imshow("Plate Camera", plate_img)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            time.sleep(0.01) # Small delay to prevent busy-waiting
    except KeyboardInterrupt:
        logger.info("Exiting camera test.")
    finally:
        cam.release()
        cv2.destroyAllWindows()