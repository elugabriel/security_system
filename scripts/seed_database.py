import csv
import os
import numpy as np
import sys

# Adjust sys.path to find modules from parent directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.database_manager import DatabaseManager
from modules.facial_recognition import FaceRecognitionSystem
from modules.utils import logger # Using the shared logger

def seed_database():
    db_manager = DatabaseManager()
    
    # Initialize FaceRecognitionSystem temporarily to generate embeddings
    # We pass a dummy db_manager as it won't be used for loading in this context
    # but the constructor expects it.
    face_recognizer = FaceRecognitionSystem(db_manager) 

    logger.info("🌱 Seeding simulated national and vehicle databases...")

    # --- Seed National Database ---
    national_csv_path = 'demo_data/national_db.csv'
    if os.path.exists(national_csv_path):
        with open(national_csv_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row['name']
                national_id = row['national_id']
                status = row['status']
                face_image_filename = row['face_image_filename'] # New column in CSV
                
                face_embedding = None
                if face_image_filename:
                    image_path = os.path.join('demo_data', 'sample_faces', face_image_filename)
                    if os.path.exists(image_path):
                        try:
                            face_embedding = face_recognizer.generate_face_embedding(image_path)
                            if face_embedding is not None:
                                logger.info(f"Generated embedding for {name} from {face_image_filename}")
                            else:
                                logger.warning(f"Could not generate embedding for {name} from {face_image_filename}")
                        except Exception as e:
                            logger.error(f"Error generating embedding for {name} from {face_image_filename}: {e}")
                    else:
                        logger.warning(f"Face image not found for {name} at {image_path}. Skipping embedding.")

                db_manager.add_national_person(name, national_id, face_embedding, status)
                logger.debug(f"Added national person: {name} ({national_id})")
        logger.info(f"✅ National database seeded from {national_csv_path}")
    else:
        logger.warning(f"National database CSV not found at {national_csv_path}. Skipping national_db seeding.")

    # --- Seed Vehicle Database ---
    vehicle_csv_path = 'demo_data/vehicle_db.csv'
    if os.path.exists(vehicle_csv_path):
        with open(vehicle_csv_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                db_manager.add_vehicle_info(
                    plate_number=row['plate_number'],
                    owner_national_id=row['owner_national_id'],
                    vin=row['vin'],
                    make=row['make'],
                    model=row['model'],
                    color=row['color'],
                    status=row['status']
                )
                logger.debug(f"Added vehicle: {row['plate_number']}")
        logger.info(f"✅ Vehicle database seeded from {vehicle_csv_path}")
    else:
        logger.warning(f"Vehicle database CSV not found at {vehicle_csv_path}. Skipping vehicle_db seeding.")

    logger.info("Done seeding databases.")

if __name__ == "__main__":
    # Ensure virtual environment is active before running this script
    if 'VIRTUAL_ENV' not in os.environ:
        logger.error("Virtual environment not active. Please activate it first: source venv/bin/activate")
        sys.exit(1)
    
    seed_database()