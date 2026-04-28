"""
Parse marking schemes and extract scoring criteria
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
from document_handlers.docx_handler import DOCXHandler
from nlp.keyword_extractor import KeywordExtractor


class MarkingSchemeParser:
    """Parse marking schemes and extract scoring criteria"""

    @staticmethod
    def parse_marking_scheme(file_path: str) -> Dict:
        """Parse marking scheme from various formats"""
        try:
            extension = get_file_extension(file_path)

            if extension == 'docx':
                text = DOCXHandler.extract_text(file_path)
                tables = DOCXHandler.extract_tables(file_path)
            elif extension == 'pdf':
                images = PDFHandler.extract_pages_as_images(file_path)
                text = '\n'.join([OCREngine.extract_text(img)
                                 for img in images])
                tables = []
            elif extension in ['jpg', 'jpeg', 'png']:
                text = OCREngine.extract_text(file_path)
                tables = []
            else:
                raise ValueError(f"Unsupported format: {extension}")

            # Parse from text and tables
            criteria = MarkingSchemeParser.extract_marking_criteria(text)
            if tables:
                criteria.update(
                    MarkingSchemeParser.extract_from_tables(tables))

            logger.info(
                f"Marking scheme parsed: {len(criteria)} criteria found")

            return {
                'file': file_path,
                'format': extension,
                'total_criteria': len(criteria),
                'criteria': criteria
            }
        except Exception as e:
            logger.error(f"Error parsing marking scheme: {e}")
            raise

    @staticmethod
    def extract_marking_criteria(text: str) -> Dict[str, Dict]:
        """Extract marking criteria from text"""
        try:
            criteria = {}

            # Pattern to match question marks: Q1: 5 marks, Q1(a): 3 marks, etc.
            marks_pattern = r'[Qq](?:uestion)?\s*(\d+(?:\s*[a-z])?(?:$$[a-z]$$)?)\s*:?\s*(\d+)\s*marks?'

            matches = re.finditer(marks_pattern, text, re.IGNORECASE)

            for match in matches:
                q_num = match.group(1).strip()
                marks = int(match.group(2))

                # Extract keywords for this question
                question_section = text[match.start():match.start() + 500]
                keywords = KeywordExtractor.extract_keywords(
                    question_section, n_keywords=5)

                criteria[q_num] = {
                    'total_marks': marks,
                    'keywords': keywords,
                    'synonyms': {},
                    'diagram_required': 'diagram' in question_section.lower() or 'figure' in question_section.lower()
                }

            logger.info(
                f"Extracted marking criteria for {len(criteria)} questions")
            return criteria
        except Exception as e:
            logger.error(f"Error extracting marking criteria: {e}")
            return {}

    @staticmethod
    def extract_from_tables(tables: List[List[List[str]]]) -> Dict[str, Dict]:
        """Extract marking criteria from tables"""
        try:
            criteria = {}

            for table in tables:
                for row in table:
                    if len(row) >= 2:
                        q_num = row[0].strip()
                        marks_text = row[-1].strip()

                        # Try to extract marks
                        marks_match = re.search(r'(\d+)', marks_text)
                        if marks_match:
                            marks = int(marks_match.group(1))
                            keywords = KeywordExtractor.extract_keywords(
                                ' '.join(row[1:-1]),
                                n_keywords=5
                            )

                            criteria[q_num] = {
                                'total_marks': marks,
                                'keywords': keywords,
                                'from_table': True
                            }

            logger.info(f"Extracted {len(criteria)} criteria from tables")
            return criteria
        except Exception as e:
            logger.error(f"Error extracting criteria from tables: {e}")
            return {}

    @staticmethod
    def to_json(parsed_scheme: Dict) -> str:
        """Convert parsed scheme to JSON"""
        return json.dumps(parsed_scheme, indent=2)
