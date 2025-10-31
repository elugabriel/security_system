import face_recognition
import cv2
import numpy as np
import os
from modules.database_manager import DatabaseManager
from modules.utils import load_config, logger

class FaceRecognitionSystem:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.system_config = load_config("config/system_config.json")
        self.face_recognition_threshold = self.system_config.get("face_recognition_threshold", 0.6)

        self.known_face_encodings = []
        self.known_face_national_ids = []
        self.known_face_names = []
        self._load_known_faces()
        
        # dlib models for face_recognition library
        # These are usually handled internally by face_recognition but good to ensure models are present
        # face_recognition_model.dat and shape_predictor_68_face_landmarks.dat are expected to be in models/

    def _load_known_faces(self):
        logger.info("Loading known faces from national_db...")
        self.known_face_encodings = []
        self.known_face_national_ids = []
        self.known_face_names = []

        persons = self.db_manager.get_all_national_persons()
        for person in persons:
            person_id, name, national_id, face_embedding, status = person
            if face_embedding is not None:
                # Assuming face_embedding is a numpy array (BLOB converted)
                self.known_face_encodings.append(face_embedding)
                self.known_face_national_ids.append(national_id)
                self.known_face_names.append(name)
                logger.debug(f"Loaded known face: {name} ({national_id})")
        logger.info(f"Loaded {len(self.known_face_encodings)} known faces.")

    def process_frame(self, frame):
        # Resize frame for faster processing (optional, but recommended for Pi)
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = small_frame[:, :, ::-1] # Convert BGR to RGB

        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        detections = []
        for face_encoding, face_location in zip(face_encodings, face_locations):
            name = "Unknown"
            national_id = None
            status = "unknown"
            
            # Compare current face with known faces
            face_distances = face_recognition.face_distances(self.known_face_encodings, face_encoding)
            
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                if face_distances[best_match_index] < self.face_recognition_threshold:
                    name = self.known_face_names[best_match_index]
                    national_id = self.known_face_national_ids[best_match_index]
                    # Fetch status from DB (could be part of initial load, but for dynamic updates)
                    person_data = self.db_manager.get_national_person_by_id(national_id)
                    if person_data:
                        status = person_data[4] # status is the 5th element

            detections.append({
                "name": name,
                "national_id": national_id,
                "status": status,
                "location": face_location, # (top, right, bottom, left)
                "confidence": 1 - face_distances[best_match_index] if len(face_distances) > 0 else 0
            })
            
            logger.debug(f"Detected face: {name} ({national_id}), Status: {status}")

        return detections
    
    def generate_face_embedding(self, image_path):
        image = face_recognition.load_image_file(image_path)
        face_locations = face_recognition.face_locations(image)
        if len(face_locations) == 0:
            logger.warning(f"No face found in {image_path}. Cannot generate embedding.")
            return None
        if len(face_locations) > 1:
            logger.warning(f"Multiple faces found in {image_path}. Using the first one.")

        face_encoding = face_recognition.face_encodings(image, [face_locations[0]])[0]
        return face_encoding
