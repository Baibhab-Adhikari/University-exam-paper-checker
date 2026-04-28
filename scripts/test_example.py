"""
Example test cases demonstrating backend usage
"""
import json
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from parsers.question_parser import QuestionParser
from parsers.marking_scheme_parser import MarkingSchemeParser
from parsers.answer_sheet_parser import AnswerSheetParser
from scoring.scoring_engine import ScoringEngine
from nlp.keyword_extractor import KeywordExtractor
from nlp.matcher import TextMatcher
from utils.logger import logger

def test_keyword_extraction():
    """Test keyword extraction"""
    print("\n=== Testing Keyword Extraction ===")
    
    sample_text = """
    Photosynthesis is a process by which plants use sunlight, water, and carbon dioxide 
    to create oxygen and energy in the form of glucose. The chloroplast is the site of 
    photosynthesis in plant cells. Light reactions and dark reactions are the two main stages.
    """
    
    keywords = KeywordExtractor.extract_keywords(sample_text, n_keywords=5)
    print(f"Extracted keywords: {keywords}")
    
    synonyms = KeywordExtractor.expand_synonyms(keywords)
    print(f"Synonyms expanded: {json.dumps({k: list(v) for k, v in synonyms.items()}, indent=2)}")

def test_fuzzy_matching():
    """Test fuzzy matching"""
    print("\n=== Testing Fuzzy Matching ===")
    
    text1 = "photosynthesis occurs in chloroplasts"
    text2 = "photosynthesis happens in the chloroplast"
    
    matched, score = TextMatcher.fuzzy_match(text1, text2)
    print(f"Text 1: {text1}")
    print(f"Text 2: {text2}")
    print(f"Matched: {matched}, Score: {score}")

def test_scoring():
    """Test scoring engine"""
    print("\n=== Testing Scoring Engine ===")
    
    marking_scheme = {
        'Q1': {
            'total_marks': 5,
            'keywords': ['photosynthesis', 'chloroplast', 'light', 'glucose'],
            'diagram_required': False
        },
        'Q2': {
            'total_marks': 3,
            'keywords': ['mitochondria', 'ATP', 'energy'],
            'diagram_required': True
        }
    }
    
    student_answers = {
        'Q1': {
            'raw_text': 'Photosynthesis is the process where plants use light and chloroplasts to make glucose.',
            'keywords': ['photosynthesis', 'light', 'chloroplast', 'glucose'],
            'has_diagram': False
        },
        'Q2': {
            'raw_text': 'Mitochondria produce ATP which provides energy for cells.',
            'keywords': ['mitochondria', 'ATP', 'energy'],
            'has_diagram': True
        }
    }
    
    results = ScoringEngine.score_all_answers(student_answers, marking_scheme)
    
    print(json.dumps(results, indent=2))

def test_question_parsing():
    """Test question parsing"""
    print("\n=== Testing Question Parsing ===")
    
    sample_question_text = """
    Question 1: What is photosynthesis?
    (a) Define photosynthesis
    (b) Name the organelle where photosynthesis occurs
    
    Question 2: Explain cellular respiration (3 marks)
    """
    
    questions = QuestionParser.extract_questions(sample_question_text)
    print(json.dumps(questions, indent=2))

def test_marking_scheme_parsing():
    """Test marking scheme parsing"""
    print("\n=== Testing Marking Scheme Parsing ===")
    
    sample_marking_text = """
    Question 1: 5 marks
    Keywords: photosynthesis, chloroplast, glucose
    
    Question 2: 3 marks
    Keywords: mitochondria, ATP, respiration
    Diagram required
    """
    
    criteria = MarkingSchemeParser.extract_marking_criteria(sample_marking_text)
    print(json.dumps(criteria, indent=2))

if __name__ == "__main__":
    print("=" * 50)
    print("Answer Sheet Evaluation Backend - Test Suite")
    print("=" * 50)
    
    test_keyword_extraction()
    test_fuzzy_matching()
    test_question_parsing()
    test_marking_scheme_parsing()
    test_scoring()
    
    print("\n" + "=" * 50)
    print("Test suite complete!")
    print("=" * 50)
