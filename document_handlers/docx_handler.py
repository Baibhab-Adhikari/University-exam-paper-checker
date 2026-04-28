"""
DOCX document handling
"""
from docx import Document
from typing import Tuple
from utils.logger import logger


class DOCXHandler:
    """Handle DOCX document operations"""

    @staticmethod
    def extract_text(docx_path: str) -> str:
        """Extract all text from DOCX file"""
        try:
            doc = Document(docx_path)
            text = '\n'.join([paragraph.text for paragraph in doc.paragraphs])
            logger.info(f"Text extracted from DOCX: {len(text)} characters")
            return text
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {e}")
            raise

    @staticmethod
    def extract_tables(docx_path: str) -> list:
        """Extract tables from DOCX file"""
        try:
            doc = Document(docx_path)
            tables = []

            for table in doc.tables:
                table_data = []
                for row in table.rows:
                    row_data = [cell.text for cell in row.cells]
                    table_data.append(row_data)
                tables.append(table_data)

            logger.info(f"Extracted {len(tables)} tables from DOCX")
            return tables
        except Exception as e:
            logger.error(f"Error extracting tables from DOCX: {e}")
            raise
