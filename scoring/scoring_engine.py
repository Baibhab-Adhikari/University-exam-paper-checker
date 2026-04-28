"""
Scoring engine for evaluating student answers
"""
import json
from typing import Dict, List, Tuple
import config
from utils.logger import logger
from nlp.matcher import TextMatcher
from nlp.keyword_extractor import KeywordExtractor


class ScoringEngine:
    """Score student answers based on marking scheme"""

    @staticmethod
    def score_answer(student_answer: Dict, marking_criteria: Dict,
                     question_num: str) -> Dict:
        """Score a single student answer"""
        try:
            if question_num not in marking_criteria:
                logger.warning(f"No marking criteria for {question_num}")
                return {'error': f'No criteria for {question_num}'}

            criteria = marking_criteria[question_num]
            total_marks = criteria['total_marks']
            keywords = criteria.get('keywords', [])

            # Match keywords
            student_keywords = student_answer.get('keywords', [])
            keyword_matches = TextMatcher.match_keywords(
                student_keywords, keywords)

            matched_count = sum(
                1 for m in keyword_matches.values() if m['matched'])
            keyword_score = (matched_count / len(keywords)) * \
                total_marks if keywords else 0

            # Check diagram if required
            diagram_score = 0
            diagram_present = student_answer.get('has_diagram', False)
            diagram_required = criteria.get('diagram_required', False)

            if diagram_required:
                diagram_score = (0.3 * total_marks) if diagram_present else 0
                keyword_score *= 0.7

            # Calculate final score
            final_score = min(keyword_score + diagram_score, total_marks)
            final_score = round(final_score, 2)

            # Determine if partial credit
            is_partial = 0 < final_score < total_marks

            logger.info(f"Scored Q{question_num}: {final_score}/{total_marks}")

            return {
                'question': question_num,
                'score': final_score,
                'out_of': total_marks,
                'percentage': round((final_score / total_marks) * 100, 2) if total_marks > 0 else 0,
                'matched_keywords': [k for k, m in keyword_matches.items() if m['matched']],
                'missing_keywords': [k for k, m in keyword_matches.items() if not m['matched']],
                'diagram_present': diagram_present,
                'diagram_required': diagram_required,
                'is_partial': is_partial,
                'details': f"Matched {matched_count}/{len(keywords)} keywords" +
                (", diagram present" if diagram_present else ", diagram missing" if diagram_required else "")
            }
        except Exception as e:
            logger.error(f"Error scoring answer: {e}")
            return {'error': str(e)}

    @staticmethod
    def score_all_answers(student_answers: Dict, marking_scheme: Dict) -> Dict:
        """Score all student answers"""
        try:
            scores = {}
            total_obtained = 0
            total_possible = 0

            for question_num, answer in student_answers.items():
                score_result = ScoringEngine.score_answer(
                    answer, marking_scheme, question_num)
                scores[question_num] = score_result

                if 'error' not in score_result:
                    total_obtained += score_result['score']
                    total_possible += score_result['out_of']

            final_percentage = (total_obtained / total_possible) * \
                100 if total_possible > 0 else 0

            logger.info(
                f"Total score: {total_obtained}/{total_possible} ({final_percentage:.2f}%)")

            return {
                'scores': scores,
                'total_obtained': round(total_obtained, 2),
                'total_possible': total_possible,
                'percentage': round(final_percentage, 2),
                'grade': ScoringEngine.calculate_grade(final_percentage)
            }
        except Exception as e:
            logger.error(f"Error scoring all answers: {e}")
            return {'error': str(e)}

    @staticmethod
    def calculate_grade(percentage: float) -> str:
        """Calculate letter grade from percentage"""
        if percentage >= 90:
            return 'A'
        elif percentage >= 80:
            return 'B'
        elif percentage >= 70:
            return 'C'
        elif percentage >= 60:
            return 'D'
        else:
            return 'F'
