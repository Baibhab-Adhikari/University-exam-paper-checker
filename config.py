"""
Configuration and settings for the Answer Sheet Evaluation Backend
"""
import os
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOADS_QUESTIONS = UPLOAD_DIR / "questions"
UPLOADS_MARKING_SCHEMES = UPLOAD_DIR / "marking_schemes"
UPLOADS_ANSWER_SHEETS = UPLOAD_DIR / "answer_sheets"

# Create upload directories
for directory in [UPLOADS_QUESTIONS, UPLOADS_MARKING_SCHEMES, UPLOADS_ANSWER_SHEETS]:
    directory.mkdir(parents=True, exist_ok=True)

# OCR Settings
OCR_LANGUAGE = "eng"
OCR_CONFIG = "--psm 6"  # PSM 6: Assume a single uniform block of text

# NLP Settings
KEYWORD_EXTRACTION_METHOD = "tfidf"  # Options: tfidf, textrank
MIN_KEYWORD_LENGTH = 2
FUZZY_MATCH_THRESHOLD = 75  # 0-100

# Scoring Settings
DIAGRAM_MATCH_WEIGHT = 0.3
KEYWORD_MATCH_WEIGHT = 0.7
PARTIAL_CREDIT_THRESHOLD = 0.5

# File upload limits
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_QUESTION_FORMATS = ["pdf", "jpg", "jpeg", "png", "docx"]
ALLOWED_MARKING_FORMATS = ["pdf", "jpg", "jpeg", "png", "docx"]
ALLOWED_ANSWER_FORMATS = ["pdf", "jpg", "jpeg", "png"]

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = BASE_DIR / "logs" / "backend.log"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
