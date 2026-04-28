"""
Image processing and enhancement for OCR
"""
import cv2
import numpy as np
from typing import Tuple
from utils.logger import logger


class ImageProcessor:
    """Process and enhance images for OCR"""

    @staticmethod
    def load_image(image_path: str) -> np.ndarray:
        """Load image from file"""
        try:
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Could not load image: {image_path}")
            logger.info(f"Image loaded: {image_path}")
            return image
        except Exception as e:
            logger.error(f"Error loading image: {e}")
            raise

    @staticmethod
    def fix_skew(image: np.ndarray) -> np.ndarray:
        """Correct skewed images using edge detection"""
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 100, 200)
            lines = cv2.HoughLinesP(
                edges, 1, np.pi/180, 100, minLineLength=100, maxLineGap=10)

            if lines is not None:
                angles = []
                for line in lines:
                    x1, y1, x2, y2 = line[0]
                    angle = np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi
                    angles.append(angle)

                median_angle = np.median(angles)
                if abs(median_angle) > 0.5:
                    h, w = image.shape[:2]
                    center = (w // 2, h // 2)
                    matrix = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                    image = cv2.warpAffine(image, matrix, (w, h))
                    logger.info(
                        f"Image skew corrected: {median_angle:.2f} degrees")

            return image
        except Exception as e:
            logger.error(f"Error fixing skew: {e}")
            return image

    @staticmethod
    def denoise(image: np.ndarray) -> np.ndarray:
        """Remove noise from image"""
        try:
            denoised = cv2.fastNlMeansDenoising(image, None, 10, 10, 21)
            logger.info("Image denoised")
            return denoised
        except Exception as e:
            logger.error(f"Error denoising image: {e}")
            return image

    @staticmethod
    def enhance_contrast(image: np.ndarray) -> np.ndarray:
        """Enhance image contrast"""
        try:
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            enhanced = cv2.merge([l, a, b])
            enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
            logger.info("Image contrast enhanced")
            return enhanced
        except Exception as e:
            logger.error(f"Error enhancing contrast: {e}")
            return image

    @staticmethod
    def binarize(image: np.ndarray) -> np.ndarray:
        """Convert image to binary for better OCR"""
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            _, binary = cv2.threshold(
                gray, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            logger.info("Image binarized")
            return binary
        except Exception as e:
            logger.error(f"Error binarizing image: {e}")
            return image

    @staticmethod
    def process_for_ocr(image_path: str) -> np.ndarray:
        """Full preprocessing pipeline for OCR"""
        try:
            image = ImageProcessor.load_image(image_path)
            image = ImageProcessor.fix_skew(image)
            image = ImageProcessor.denoise(image)
            image = ImageProcessor.enhance_contrast(image)
            image = ImageProcessor.binarize(image)
            logger.info("Image preprocessing complete")
            return image
        except Exception as e:
            logger.error(f"Error in OCR preprocessing: {e}")
            raise
