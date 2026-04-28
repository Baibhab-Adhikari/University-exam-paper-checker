"""
Parse question papers and extract questions
"""
import re
import json
from typing import List, Dict
from pathlib import Path
import config
from utils.logger import logger
from utils.file_handler import get_file_extension, validate_file_format
from ocr.ocr_engine import OCREngine
from document_handlers.pdf_handler import PDFHandler
from document_handlers.docx_handler import DOCXHandler


class QuestionParser:
    """Parse question papers and extract structured questions"""

    @staticmethod
    def parse_question_paper(file_path: str) -> Dict:
        """Parse question paper from various formats"""
        try:
            extension = get_file_extension(file_path)

            if extension == 'docx':
                text = DOCXHandler.extract_text(file_path)
            elif extension == 'pdf':
                images = PDFHandler.extract_pages_as_images(file_path)
                text = '\n'.join([OCREngine.extract_text(img)
                                 for img in images])
            elif extension in ['jpg', 'jpeg', 'png']:
                text = OCREngine.extract_handwritten_text(file_path)
            else:
                raise ValueError(f"Unsupported format: {extension}")

            questions = QuestionParser.extract_questions(text)
            logger.info(f"Questions parsed: {len(questions)} questions found")

            return {
                'file': file_path,
                'format': extension,
                'total_questions': len(questions),
                'questions': questions
            }
        except Exception as e:
            logger.error(f"Error parsing question paper: {e}")
            raise

    @staticmethod
    def extract_questions(text: str) -> List[Dict]:
        """Extract questions from text"""
        try:
            questions = []

            # Pattern to match question numbers: Q1, Q1(a), Q1.1, etc.
            question_pattern = r'[Qq](?:uestion)?\s*(\d+(?:\s*[a-z])?(?:$$[a-z]$$)?)'

            # Split text by question markers
            parts = re.split(question_pattern, text)

            for i in range(1, len(parts), 2):
                if i + 1 < len(parts):
                    q_num = parts[i].strip()
                    q_text = parts[i + 1].strip()

                    # Extract sub-questions if present
                    sub_questions = QuestionParser.extract_sub_questions(
                        q_text)

                    questions.append({
                        'question_number': q_num,
                        'question_text': q_text[:500],  # Limit to 500 chars
                        'sub_questions': sub_questions,
                        'full_text': q_text
                    })

            logger.info(f"Extracted {len(questions)} questions")
            return questions
        except Exception as e:
            logger.error(f"Error extracting questions: {e}")
            return []

    @staticmethod
    def extract_sub_questions(question_text: str) -> List[Dict]:
        """Extract sub-questions from main question"""
        try:
            sub_questions = []

            # Pattern for sub-questions: (a), (b), or i), ii), etc.
            sub_pattern = r'$$?([a-z]|[ivx]+)$$\s*'

            parts = re.split(sub_pattern, question_text)

            for i in range(1, len(parts), 2):
                if i + 1 < len(parts):
                    sub_num = parts[i].strip()
                    sub_text = parts[i + 1].strip()

                    sub_questions.append({
                        'sub_number': sub_num,
                        'text': sub_text[:300]
                    })

            return sub_questions
        except Exception as e:
            logger.error(f"Error extracting sub-questions: {e}")
            return []

    @staticmethod
    def to_json(parsed_questions: Dict) -> str:
        """Convert parsed questions to JSON"""
        return json.dumps(parsed_questions, indent=2)
