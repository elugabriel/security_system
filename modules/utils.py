import datetime
import os
import cv2
import json
import logging

def get_timestamp_str():
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

def save_image(directory, filename, image):
    if not os.path.exists(directory):
        os.makedirs(directory)
    filepath = os.path.join(directory, filename)
    cv2.imwrite(filepath, image)
    return filepath

def load_config(config_path):
    with open(config_path, 'r') as f:
        return json.load(f)

def setup_logging(log_file, log_level_str):
    log_level = getattr(logging, log_level_str.upper(), logging.INFO)
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging("data/logs/system.log", load_config("config/system_config.json")["log_level"])