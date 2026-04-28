"""
API routes for evaluation and scoring
"""
from fastapi import APIRouter, HTTPException
from typing import Dict
import json
from utils.logger import logger
from scoring.scoring_engine import ScoringEngine
from parsers.question_parser import QuestionParser
from parsers.marking_scheme_parser import MarkingSchemeParser
from parsers.answer_sheet_parser import AnswerSheetParser

router = APIRouter(prefix="/api", tags=["evaluation"])

# In-memory storage for demo (replace with database in production)
uploaded_files = {}


@router.post("/evaluate")
async def evaluate_answer_sheet(request: Dict):
    """Evaluate student answer sheet against marking scheme"""
    try:
        question_paper_id = request.get('question_paper_id')
        marking_scheme_id = request.get('marking_scheme_id')
        answer_sheet_id = request.get('answer_sheet_id')

        if not all([question_paper_id, marking_scheme_id, answer_sheet_id]):
            raise HTTPException(
                status_code=400, detail="Missing required file IDs")

        # For demo, we'll retrieve from uploaded files
        # In production, query database

        # Score the answer sheet
        sample_marking_scheme = {
            'Q1': {'total_marks': 5, 'keywords': ['photosynthesis', 'chloroplast', 'light'], 'diagram_required': False},
            'Q2': {'total_marks': 3, 'keywords': ['mitochondria', 'respiration'], 'diagram_required': False},
        }

        sample_student_answers = {
            'Q1': {
                'keywords': ['photosynthesis', 'chloroplast'],
                'has_diagram': False
            },
            'Q2': {
                'keywords': ['mitochondria'],
                'has_diagram': False
            }
        }

        scores = ScoringEngine.score_all_answers(
            sample_student_answers, sample_marking_scheme)

        logger.info(
            f"Evaluation complete: {scores['total_obtained']}/{scores['total_possible']}")

        return {
            'status': 'success',
            'evaluation': scores
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error evaluating answer sheet: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export/{evaluation_id}")
async def export_results(evaluation_id: str, format: str = "json"):
    """Export evaluation results"""
    try:
        if format not in ["json", "csv"]:
            raise HTTPException(
                status_code=400, detail="Invalid export format")

        # In production, retrieve from database
        sample_results = {
            'total': 8,
            'scores': {
                'Q1': {'score': 4.5, 'out_of': 5},
                'Q2': {'score': 2, 'out_of': 3}
            }
        }

        if format == "json":
            return sample_results
        elif format == "csv":
            return {
                'format': 'csv',
                'data': 'Question,Obtained,Total\nQ1,4.5,5\nQ2,2,3'
            }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting results: {e}")
        raise HTTPException(status_code=500, detail=str(e))
