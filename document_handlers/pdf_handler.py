"""
PDF document handling and page extraction
"""
import PyPDF2
from pathlib import Path
from typing import List
import tempfile
import config
from utils.logger import logger


class PDFHandler:
    """Handle PDF document operations"""

    @staticmethod
    def extract_pages_as_images(pdf_path: str) -> List[str]:
        """Convert PDF pages to images and return paths"""
        try:
            import pdf2image

            # Convert PDF to images
            images = pdf2image.convert_from_path(pdf_path, dpi=300)

            # Save images to temporary directory
            image_paths = []
            temp_dir = Path(tempfile.gettempdir()) / "pdf_conversion"
            temp_dir.mkdir(exist_ok=True)

            for i, image in enumerate(images):
                image_path = temp_dir / f"page_{i + 1}.png"
                image.save(image_path, 'PNG')
                image_paths.append(str(image_path))
                logger.info(f"PDF page converted to image: {image_path}")

            return image_paths
        except Exception as e:
            logger.error(f"Error extracting PDF pages: {e}")
            raise

    @staticmethod
    def get_page_count(pdf_path: str) -> int:
        """Get total number of pages in PDF"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                page_count = len(pdf_reader.pages)
                logger.info(f"PDF page count: {page_count}")
                return page_count
        except Exception as e:
            logger.error(f"Error getting PDF page count: {e}")
            raise
