"""
OCR engine for text extraction from images
"""
import pytesseract
import cv2
import numpy as np
from typing import List, Dict, Tuple
from PIL import Image
import config
from utils.logger import logger
from ocr.image_processor import ImageProcessor


class OCREngine:
    """Extract text and handle OCR operations"""

    @staticmethod
    def extract_text(image_path: str) -> str:
        """Extract text from image using Tesseract"""
        try:
            # Preprocess image for better OCR
            processed_image = ImageProcessor.process_for_ocr(image_path)

            # Apply Tesseract OCR
            text = pytesseract.image_to_string(
                processed_image,
                lang=config.OCR_LANGUAGE,
                config=config.OCR_CONFIG
            )
            logger.info(f"OCR extraction complete for {image_path}")
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text: {e}")
            raise

    @staticmethod
    def extract_text_with_confidence(image_path: str) -> List[Dict]:
        """Extract text with confidence scores"""
        try:
            processed_image = ImageProcessor.process_for_ocr(image_path)
            data = pytesseract.image_to_data(
                processed_image,
                lang=config.OCR_LANGUAGE,
                output_type=pytesseract.Output.DICT
            )

            results = []
            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 0:  # Only include confident predictions
                    results.append({
                        'text': data['text'][i],
                        'confidence': int(data['conf'][i]),
                        'x': int(data['left'][i]),
                        'y': int(data['top'][i]),
                        'width': int(data['width'][i]),
                        'height': int(data['height'][i])
                    })

            logger.info(
                f"OCR extraction with confidence complete: {len(results)} words")
            return results
        except Exception as e:
            logger.error(f"Error extracting text with confidence: {e}")
            raise

    @staticmethod
    def extract_diagram_labels(image_path: str) -> List[str]:
        """Extract labels from diagrams in images"""
        try:
            processed_image = ImageProcessor.process_for_ocr(image_path)
            text = pytesseract.image_to_string(
                processed_image,
                lang=config.OCR_LANGUAGE
            )

            # Extract lines that are likely labels (short, single words)
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            labels = [line for line in lines if len(
                line.split()) <= 3 and len(line) < 50]

            logger.info(f"Extracted {len(labels)} diagram labels")
            return labels
        except Exception as e:
            logger.error(f"Error extracting diagram labels: {e}")
            raise

    @staticmethod
    def extract_handwritten_text(image_path: str) -> str:
        """Extract handwritten text (optimized parameters)"""
        try:
            image = ImageProcessor.load_image(image_path)
            image = ImageProcessor.fix_skew(image)
            image = ImageProcessor.denoise(image)
            image = ImageProcessor.enhance_contrast(image)

            # For handwritten text, use different PSM
            custom_config = "--psm 3"  # PSM 3: Fully automatic page segmentation with OSD
            text = pytesseract.image_to_string(
                image,
                lang=config.OCR_LANGUAGE,
                config=custom_config
            )

            logger.info("Handwritten text extraction complete")
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting handwritten text: {e}")
            raise
