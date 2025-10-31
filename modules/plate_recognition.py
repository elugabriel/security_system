import easyocr
import cv2
from modules.utils import logger, load_config
import numpy as np

class PlateRecognition:
    def __init__(self):
        self.reader = easyocr.Reader(['en'], gpu=False) # 'en' for English plates, gpu=False for Pi
        self.system_config = load_config("config/system_config.json")
        self.min_plate_confidence = self.system_config.get("min_plate_confidence", 0.7)
        logger.info("EasyOCR Reader initialized.")

    def detect_plate(self, frame):
        """
        Detects and recognizes license plates in a given image frame.
        Returns a list of dictionaries with detected plates and their confidence.
        """
        if frame is None:
            logger.warning("Received empty frame for plate recognition.")
            return []

        # Convert to grayscale for better OCR performance, if needed
        # gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # EasyOCR expects RGB or BGR, but it handles BGR from OpenCV fine
        results = self.reader.readtext(frame)
        
        detected_plates = []
        for (bbox, text, prob) in results:
            # Clean and filter results
            cleaned_text = "".join(filter(str.isalnum, text)).upper()
            
            # Simple heuristic for plate format (e.g., min length)
            if len(cleaned_text) >= 4 and prob >= self.min_plate_confidence:
                detected_plates.append({
                    "plate_number": cleaned_text,
                    "confidence": prob,
                    "bbox": bbox # Bounding box coordinates
                })
                logger.debug(f"Detected plate: {cleaned_text} (Conf: {prob:.2f})")
        
        return detected_plates

if __name__ == "__main__":
    # Example usage for testing
    plate_recognizer = PlateRecognition()
    # Create a dummy image for testing
    dummy_image = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.putText(dummy_image, "ABC123", (100, 200), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
    
    logger.info("Testing PlateRecognition with dummy image...")
    plates = plate_recognizer.detect_plate(dummy_image)
    if plates:
        for plate in plates:
            logger.info(f"Test detected plate: {plate['plate_number']} (Confidence: {plate['confidence']:.2f})")
    else:
        logger.info("No plates detected in dummy image (this is expected if OCR struggles with simple text).")

    # To properly test, you would need an actual image with a license plate:
    # try:
    #     test_img = cv2.imread("path/to/test_plate.jpg")
    #     if test_img is not None:
    #         plates = plate_recognizer.detect_plate(test_img)
    #         for plate in plates:
    #             print(f"Detected plate: {plate['plate_number']} (Confidence: {plate['confidence']:.2f})")
    #     else:
    #         print("Could not load test image.")
    # except FileNotFoundError:
    #     print("Test image not found. Please provide one for proper testing.")