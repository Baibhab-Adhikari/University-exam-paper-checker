"""
Fuzzy matching and similarity comparison
"""
from typing import List, Dict, Tuple
from fuzzywuzzy import fuzz
from fuzzywuzzy import process
import config
from utils.logger import logger


class TextMatcher:
    """Match and compare text similarity"""

    @staticmethod
    def fuzzy_match(text1: str, text2: str, threshold: int = config.FUZZY_MATCH_THRESHOLD) -> Tuple[bool, int]:
        """Fuzzy match two text strings"""
        try:
            ratio = fuzz.token_set_ratio(text1.lower(), text2.lower())
            matched = ratio >= threshold
            return matched, ratio
        except Exception as e:
            logger.error(f"Error in fuzzy matching: {e}")
            return False, 0

    @staticmethod
    def match_keywords(student_keywords: List[str], marking_keywords: List[str],
                       threshold: int = config.FUZZY_MATCH_THRESHOLD) -> Dict[str, Dict]:
        """Match student keywords against marking scheme keywords"""
        try:
            matches = {}

            for mark_keyword in marking_keywords:
                matched_student_kw = None
                best_score = 0

                for student_kw in student_keywords:
                    _, score = TextMatcher.fuzzy_match(
                        student_kw, mark_keyword, threshold)
                    if score > best_score:
                        best_score = score
                        matched_student_kw = student_kw

                matches[mark_keyword] = {
                    'matched': matched_student_kw is not None and best_score >= threshold,
                    'student_keyword': matched_student_kw,
                    'score': best_score
                }

            logger.info(
                f"Keyword matching complete: {sum(1 for m in matches.values() if m['matched'])}/{len(matches)} matched")
            return matches
        except Exception as e:
            logger.error(f"Error in keyword matching: {e}")
            return {}

    @staticmethod
    def semantic_similarity(text1: str, text2: str) -> float:
        """Calculate semantic similarity between texts"""
        try:
            ratio = fuzz.token_sort_ratio(text1.lower(), text2.lower())
            return ratio / 100.0
        except Exception as e:
            logger.error(f"Error calculating semantic similarity: {e}")
            return 0.0
