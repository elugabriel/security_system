import os
from modules.database_manager import DatabaseManager
from modules.utils import get_timestamp_str, save_image, logger, load_config
# import pygame # Optional for sound alerts, might require `sudo apt install libsdl2-mixer-2.0-0`

class AlertSystem:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.system_config = load_config("config/system_config.json")
        # self.alert_sound = self.system_config.get("alert_sound_file")
        # if self.alert_sound and os.path.exists(self.alert_sound):
        #     pygame.mixer.init()
        #     self.sound = pygame.mixer.Sound(self.alert_sound)
        #     logger.info(f"Alert sound loaded: {self.alert_sound}")
        # else:
        #     self.sound = None
        #     logger.warning("No valid alert sound file configured or found.")
        self.sound = None # Simplified for copy-paste, can uncomment pygame later

    def _trigger_visual_alert(self, message):
        # In a real system, this would push to dashboard, light LED, etc.
        logger.warning(f"!!! ALERT: {message} !!!")
        # if self.sound:
        #     self.sound.play()

    def log_face_detection(self, detection_info, frame):
        timestamp = get_timestamp_str()
        name = detection_info["name"]
        national_id = detection_info["national_id"]
        status = detection_info["status"]
        confidence = detection_info["confidence"]

        is_alert = False
        event_type = "face_detected"
        
        # Save the captured face image
        top, right, bottom, left = detection_info["location"]
        # Scale back the coordinates if the frame was resized for recognition
        top *= 4; right *= 4; bottom *= 4; left *= 4
        
        # Ensure coordinates are within frame bounds
        h, w, _ = frame.shape
        top = max(0, top)
        right = min(w, right)
        bottom = min(h, bottom)
        left = max(0, left)

        face_img = frame[top:bottom, left:right]
        face_filename = f"{'ALERT_' if status != 'normal' else ''}{name.replace(' ', '_')}_{timestamp}.jpg"
        face_filepath = save_image("data/captured_faces", face_filename, face_img)

        if status == "wanted":
            is_alert = True
            event_type = "face_alert_wanted"
            self._trigger_visual_alert(f"Wanted person '{name}' detected!")
        elif status == "unknown":
            event_type = "face_unknown"
        
        self.db_manager.add_log_entry(
            timestamp=timestamp,
            type="face",
            event=event_type,
            face_name=name,
            national_id=national_id,
            confidence=confidence,
            image_path=face_filepath,
            is_alert=is_alert
        )

    def log_plate_detection(self, plate_info, frame):
        timestamp = get_timestamp_str()
        plate_number = plate_info["plate_number"]
        confidence = plate_info["confidence"]

        is_alert = False
        event_type = "plate_detected"
        owner_national_id = None
        owner_name = None
        vehicle_make = None
        vehicle_model = None

        # Save the captured plate image
        # Assuming plate_info["bbox"] is [[x1,y1],[x2,y2],[x3,y3],[x4,y4]] from easyocr
        # This part requires more robust bounding box handling if EasyOCR returns non-rectangular boxes
        # For simplicity, we'll assume a rectangular crop for now.
        # Example: bbox[0] is top-left, bbox[2] is bottom-right for a rectangle
        x_coords = [int(p[0]) for p in plate_info["bbox"]]
        y_coords = [int(p[1]) for p in plate_info["bbox"]]
        x_min, x_max = min(x_coords), max(x_coords)
        y_min, y_max = min(y_coords), max(y_coords)

        # Ensure coordinates are within frame bounds
        h, w, _ = frame.shape
        x_min = max(0, x_min)
        y_min = max(0, y_min)
        x_max = min(w, x_max)
        y_max = min(h, y_max)

        plate_img = frame[y_min:y_max, x_min:x_max]
        plate_filename = f"{plate_number}_{timestamp}.jpg"
        plate_filepath = save_image("data/captured_plates", plate_filename, plate_img)

        # Lookup vehicle info and owner status
        vehicle_data = self.db_manager.get_vehicle_info(plate_number)
        if vehicle_data:
            _, _, owner_national_id, _, vehicle_make, vehicle_model, _, vehicle_status = vehicle_data
            
            if vehicle_status == "stolen":
                is_alert = True
                event_type = "plate_alert_stolen"
                self._trigger_visual_alert(f"Stolen vehicle '{plate_number}' detected!")

            # Check owner's national status
            if owner_national_id:
                person_data = self.db_manager.get_national_person_by_id(owner_national_id)
                if person_data:
                    owner_name = person_data[1] # name
                    owner_status = person_data[4] # status
                    if owner_status == "wanted":
                        is_alert = True
                        event_type = "plate_alert_owner_wanted"
                        self._trigger_visual_alert(f"Vehicle '{plate_number}' owned by wanted person '{owner_name}' detected!")
        else:
            event_type = "plate_unknown_vehicle"
            logger.info(f"Plate {plate_number} not found in vehicle database.")

        self.db_manager.add_log_entry(
            timestamp=timestamp,
            type="plate",
            event=event_type,
            plate_number=plate_number,
            national_id=owner_national_id,
            face_name=owner_name, # Storing owner name from plate detection
            vehicle_make=vehicle_make,
            confidence=confidence,
            image_path=plate_filepath,
            is_alert=is_alert
        )
