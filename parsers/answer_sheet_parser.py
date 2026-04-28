"""
Parse student answer sheets and extract answers
"""
import re
import json
from typing import List, Dict
from pathlib import Path
import config
from utils.logger import logger
from utils.file_handler import get_file_extension
from ocr.ocr_engine import OCREngine
from document_handlers.pdf_handler import PDFHandler
from nlp.keyword_extractor import KeywordExtractor


class AnswerSheetParser:
    """Parse student answer sheets and extract answers"""

    @staticmethod
    def parse_answer_sheet(file_path: str) -> Dict:
        """Parse answer sheet from PDF or image"""
        try:
            extension = get_file_extension(file_path)

            if extension == 'pdf':
                images = PDFHandler.extract_pages_as_images(file_path)
            elif extension in ['jpg', 'jpeg', 'png']:
                images = [file_path]
            else:
                raise ValueError(f"Unsupported format: {extension}")

            # Extract answers from all pages
            all_answers = {}
            all_diagrams = {}

            for page_num, image_path in enumerate(images):
                # Extract text
                text = OCREngine.extract_handwritten_text(image_path)
                page_answers = AnswerSheetParser.extract_answers(text)
                all_answers.update(page_answers)

                # Extract diagram labels
                diagram_labels = OCREngine.extract_diagram_labels(image_path)
                if diagram_labels:
                    all_diagrams[f'page_{page_num + 1}'] = diagram_labels

            logger.info(
                f"Answer sheet parsed: {len(all_answers)} answers found")

            return {
                'file': file_path,
                'format': extension,
                'total_answers': len(all_answers),
                'answers': all_answers,
                'diagrams': all_diagrams
            }
        except Exception as e:
            logger.error(f"Error parsing answer sheet: {e}")
            raise

    @staticmethod
    def extract_answers(text: str) -> Dict[str, Dict]:
        """Extract answers by question number from text"""
        try:
            answers = {}

            # Pattern to match question numbers in answers
            pattern = r'[Qq](?:uestion)?\s*(\d+(?:\s*[a-z])?(?:$$[a-z]$$)?)\s*:?\s*(.*?)(?=[Qq](?:uestion)|\Z)'

            matches = re.finditer(pattern, text, re.DOTALL | re.IGNORECASE)

            for match in matches:
                q_num = match.group(1).strip()
                answer_text = match.group(2).strip()

                # Extract keywords from answer
                keywords = KeywordExtractor.extract_keywords(
                    answer_text, n_keywords=10)

                answers[q_num] = {
                    'raw_text': answer_text[:1000],  # Limit to 1000 chars
                    'keywords': keywords,
                    'length': len(answer_text)
                }

            logger.info(f"Extracted {len(answers)} answers")
            return answers
        except Exception as e:
            logger.error(f"Error extracting answers: {e}")
            return {}

    @staticmethod
    def to_json(parsed_answers: Dict) -> str:
        """Convert parsed answers to JSON"""
        return json.dumps(parsed_answers, indent=2)
