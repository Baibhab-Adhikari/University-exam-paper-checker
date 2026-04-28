"""
API routes for file uploads
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import uuid
import config
from utils.logger import logger
from utils.file_handler import validate_file_size, validate_file_format, get_file_extension
from parsers.question_parser import QuestionParser
from parsers.marking_scheme_parser import MarkingSchemeParser
from parsers.answer_sheet_parser import AnswerSheetParser

router = APIRouter(prefix="/api", tags=["uploads"])


@router.post("/upload-question-paper")
async def upload_question_paper(file: UploadFile = File(...)):
    """Upload and parse a question paper"""
    try:
        # Validate file
        extension = get_file_extension(file.filename)
        if not validate_file_format(file.filename, config.ALLOWED_QUESTION_FORMATS):
            raise HTTPException(
                status_code=400, detail="Invalid file format for question paper")

        # Save file
        file_path = config.UPLOADS_QUESTIONS / f"{uuid.uuid4()}.{extension}"
        with open(file_path, 'wb') as f:
            f.write(await file.read())

        if not validate_file_size(str(file_path)):
            raise HTTPException(status_code=413, detail="File too large")

        # Parse question paper
        parsed = QuestionParser.parse_question_paper(str(file_path))

        logger.info(f"Question paper uploaded: {file.filename}")
        return {
            'status': 'success',
            'filename': file.filename,
            'file_id': file_path.stem,
            'data': parsed
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading question paper: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload-marking-scheme")
async def upload_marking_scheme(file: UploadFile = File(...)):
    """Upload and parse a marking scheme"""
    try:
        extension = get_file_extension(file.filename)
        if not validate_file_format(file.filename, config.ALLOWED_MARKING_FORMATS):
            raise HTTPException(
                status_code=400, detail="Invalid file format for marking scheme")

        file_path = config.UPLOADS_MARKING_SCHEMES / \
            f"{uuid.uuid4()}.{extension}"
        with open(file_path, 'wb') as f:
            f.write(await file.read())

        if not validate_file_size(str(file_path)):
            raise HTTPException(status_code=413, detail="File too large")

        parsed = MarkingSchemeParser.parse_marking_scheme(str(file_path))

        logger.info(f"Marking scheme uploaded: {file.filename}")
        return {
            'status': 'success',
            'filename': file.filename,
            'file_id': file_path.stem,
            'data': parsed
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading marking scheme: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload-answer-sheet")
async def upload_answer_sheet(file: UploadFile = File(...)):
    """Upload and parse a student answer sheet"""
    try:
        extension = get_file_extension(file.filename)
        if not validate_file_format(file.filename, config.ALLOWED_ANSWER_FORMATS):
            raise HTTPException(
                status_code=400, detail="Invalid file format for answer sheet")

        file_path = config.UPLOADS_ANSWER_SHEETS / \
            f"{uuid.uuid4()}.{extension}"
        with open(file_path, 'wb') as f:
            f.write(await file.read())

        if not validate_file_size(str(file_path)):
            raise HTTPException(status_code=413, detail="File too large")

        parsed = AnswerSheetParser.parse_answer_sheet(str(file_path))

        logger.info(f"Answer sheet uploaded: {file.filename}")
        return {
            'status': 'success',
            'filename': file.filename,
            'file_id': file_path.stem,
            'data': parsed
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading answer sheet: {e}")
        raise HTTPException(status_code=500, detail=str(e))
