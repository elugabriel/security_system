import sqlite3
import os
import numpy as np
import logging
from modules.utils import logger

class DatabaseManager:
    def __init__(self, db_path='database/security.db'):
        self.db_path = db_path
        self._ensure_db_exists()

    def _ensure_db_exists(self):
        if not os.path.exists(self.db_path):
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            with open('database/schema.sql', 'r') as f:
                cursor.executescript(f.read())
            conn.commit()
            conn.close()
            logger.info(f"Database created at {self.db_path} and schema applied.")

    def _execute_query(self, query, params=(), fetch_one=False, fetch_all=False):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute(query, params)
            conn.commit()
            if fetch_one:
                return cursor.fetchone()
            if fetch_all:
                return cursor.fetchall()
        except sqlite3.Error as e:
            logger.error(f"Database error: {e} in query: {query} with params: {params}")
            conn.rollback()
        finally:
            conn.close()
        return None

    def add_national_person(self, name, national_id, face_embedding, status='normal'):
        embedding_blob = face_embedding.tobytes() if face_embedding is not None else None
        query = "INSERT OR REPLACE INTO national_db (name, national_id, face_embedding, status) VALUES (?, ?, ?, ?)"
        self._execute_query(query, (name, national_id, embedding_blob, status))
        logger.debug(f"Added/Updated national person: {name} ({national_id})")

    def get_national_person_by_id(self, national_id):
        query = "SELECT id, name, national_id, face_embedding, status FROM national_db WHERE national_id = ?"
        row = self._execute_query(query, (national_id,), fetch_one=True)
        if row and row[3]: # If embedding exists
            row = list(row)
            row[3] = np.frombuffer(row[3], dtype=np.float64) # Assuming float64 for dlib embeddings
        return row

    def get_all_national_persons(self):
        query = "SELECT id, name, national_id, face_embedding, status FROM national_db"
        rows = self._execute_query(query, fetch_all=True)
        result = []
        for row in rows:
            if row[3]:
                row = list(row)
                row[3] = np.frombuffer(row[3], dtype=np.float64)
            result.append(row)
        return result
    
    def get_national_persons_for_dashboard(self):
        query = "SELECT id, name, national_id, status, created_at FROM national_db"
        return self._execute_query(query, fetch_all=True)


    def add_vehicle_info(self, plate_number, owner_national_id, vin, make, model, color, status='registered'):
        query = "INSERT OR REPLACE INTO vehicle_db (plate_number, owner_national_id, vin, make, model, color, status) VALUES (?, ?, ?, ?, ?, ?, ?)"
        self._execute_query(query, (plate_number, owner_national_id, vin, make, model, color, status))
        logger.debug(f"Added/Updated vehicle: {plate_number} ({owner_national_id})")

    def get_vehicle_info(self, plate_number):
        query = "SELECT id, plate_number, owner_national_id, vin, make, model, color, status FROM vehicle_db WHERE plate_number = ?"
        return self._execute_query(query, (plate_number,), fetch_one=True)

    def get_all_vehicles_for_dashboard(self):
        query = "SELECT id, plate_number, owner_national_id, vin, make, model, color, status, created_at FROM vehicle_db"
        return self._execute_query(query, fetch_all=True)

    def add_log_entry(self, timestamp, type, event, face_name=None, plate_number=None, national_id=None,
                      vehicle_make=None, confidence=None, image_path=None, is_alert=False):
        query = """
        INSERT INTO log_entries (timestamp, type, event, face_name, plate_number, national_id,
                                 vehicle_make, confidence, image_path, is_alert)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (timestamp, type, event, face_name, plate_number, national_id,
                  vehicle_make, confidence, image_path, is_alert)
        self._execute_query(query, params)
        logger.info(f"Log entry added: Type={type}, Event={event}, Alert={is_alert}")

    def get_log_entries(self, limit=100):
        query = "SELECT id, timestamp, type, event, face_name, plate_number, national_id, vehicle_make, confidence, image_path, is_alert FROM log_entries ORDER BY timestamp DESC LIMIT ?"
        return self._execute_query(query, (limit,), fetch_all=True)