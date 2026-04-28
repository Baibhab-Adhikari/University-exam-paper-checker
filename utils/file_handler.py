"""
File handling utilities for document processing
"""
import os
import shutil
from pathlib import Path
from typing import Optional, Tuple
import config
from utils.logger import logger


def save_uploaded_file(file_path: str, destination_dir: Path) -> str:
    """Save uploaded file to destination directory"""
    try:
        filename = Path(file_path).name
        destination_path = destination_dir / filename
        shutil.copy2(file_path, destination_path)
        logger.info(f"File saved: {destination_path}")
        return str(destination_path)
    except Exception as e:
        logger.error(f"Error saving file: {e}")
        raise


def get_file_extension(file_path: str) -> str:
    """Get file extension from path"""
    return Path(file_path).suffix.lower().lstrip('.')


def validate_file_size(file_path: str, max_size: int = config.MAX_FILE_SIZE) -> bool:
    """Validate file size"""
    file_size = os.path.getsize(file_path)
    if file_size > max_size:
        logger.warning(f"File size {file_size} exceeds max {max_size}")
        return False
    return True


def validate_file_format(file_path: str, allowed_formats: list) -> bool:
    """Validate file format"""
    extension = get_file_extension(file_path)
    if extension not in allowed_formats:
        logger.warning(f"Invalid file format: {extension}")
        return False
    return True
