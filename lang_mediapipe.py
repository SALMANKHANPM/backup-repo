from mediapipe.tasks import python
from mediapipe.tasks.python import text
from typing import List, Dict
import logging
logging.getLogger('mediapipe').setLevel(logging.ERROR)

def detect_language(input_text: str, model_path: str = "./language_detector.tflite") -> List[Dict[str, float]]:
    """
    Detect the language of the given input text using MediaPipe.
    
    Args:
        input_text: The text to detect language for
        model_path: Path to the language detection model file
        
    Returns:
        List of dictionaries containing language codes and their probabilities
    """
    # STEP 1: Create a LanguageDetector object
    base_options = python.BaseOptions(model_asset_path=model_path)
    options = text.LanguageDetectorOptions(base_options=base_options)
    detector = text.LanguageDetector.create_from_options(options)
    
    # STEP 2: Get the language detection result for the input text
    detection_result = detector.detect(input_text)
    
    # STEP 3: Process the detection result
    results = []
    for detection in detection_result.detections:
        results.append({
            'language_code': detection.language_code,
            'probability': detection.probability
        })
    
    return results

def print_language_detections(input_text: str, model_path: str = "./language_detector.tflite"):
    """
    Detect and print the languages for the given input text.
    
    Args:
        input_text: The text to detect language for
        model_path: Path to the language detection model file
    """
    results = detect_language(input_text, model_path)
    
    for result in results:
        print(f"{result['language_code']}: ({result['probability']:.2f})")

# Example usage:
# INPUT_TEXT = "Hello, how are you?"
# print_language_detections(INPUT_TEXT)
# 
# Or get results as a list:
# results = detect_language(INPUT_TEXT)
# print(results)