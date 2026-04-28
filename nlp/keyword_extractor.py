"""
NLP module for keyword extraction and analysis
"""
import re
from typing import List, Dict, Set
from collections import Counter
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
import config
from utils.logger import logger

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')


class KeywordExtractor:
    """Extract and process keywords from text"""

    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text"""
        # Remove special characters and extra whitespace
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text.lower()

    @staticmethod
    def tokenize(text: str) -> List[str]:
        """Tokenize text into words"""
        text = KeywordExtractor.clean_text(text)
        tokens = word_tokenize(text)
        return tokens

    @staticmethod
    def extract_keywords_tfidf(text: str, n_keywords: int = 10) -> List[str]:
        """Extract keywords using TF-IDF"""
        try:
            # Clean and split text into sentences
            sentences = text.split('.')
            sentences = [s.strip() for s in sentences if s.strip()]

            if len(sentences) < 2:
                sentences = text.split('\n')

            if not sentences:
                return []

            # Use TF-IDF
            vectorizer = TfidfVectorizer(
                max_features=n_keywords * 3,
                stop_words='english',
                ngram_range=(1, 2)
            )

            try:
                tfidf_matrix = vectorizer.fit_transform(sentences)
                feature_names = vectorizer.get_feature_names_out()

                # Get top keywords
                avg_tfidf = tfidf_matrix.mean(axis=0).A1
                top_indices = avg_tfidf.argsort()[-n_keywords:][::-1]
                keywords = [feature_names[i] for i in top_indices]

                logger.info(f"TF-IDF keywords extracted: {len(keywords)}")
                return keywords
            except ValueError:
                # If TF-IDF fails, fallback to frequency-based
                return KeywordExtractor.extract_keywords_frequency(text, n_keywords)
        except Exception as e:
            logger.error(f"Error extracting TF-IDF keywords: {e}")
            return []

    @staticmethod
    def extract_keywords_frequency(text: str, n_keywords: int = 10) -> List[str]:
        """Extract keywords by frequency"""
        try:
            tokens = KeywordExtractor.tokenize(text)
            stop_words = set(stopwords.words('english'))

            # Filter out stop words and short words
            keywords = [
                token for token in tokens
                if token not in stop_words and len(token) >= config.MIN_KEYWORD_LENGTH
            ]

            # Get most common
            counter = Counter(keywords)
            top_keywords = [word for word,
                            _ in counter.most_common(n_keywords)]

            logger.info(
                f"Frequency-based keywords extracted: {len(top_keywords)}")
            return top_keywords
        except Exception as e:
            logger.error(f"Error extracting frequency-based keywords: {e}")
            return []

    @staticmethod
    def extract_keywords(text: str, method: str = "tfidf", n_keywords: int = 10) -> List[str]:
        """Extract keywords using specified method"""
        if method == "tfidf":
            return KeywordExtractor.extract_keywords_tfidf(text, n_keywords)
        else:
            return KeywordExtractor.extract_keywords_frequency(text, n_keywords)

    @staticmethod
    def expand_synonyms(keywords: List[str]) -> Dict[str, Set[str]]:
        """Expand keywords with synonyms (using NLTK WordNet)"""
        try:
            from nltk.corpus import wordnet

            synonym_map = {}
            for keyword in keywords:
                synonyms = set()
                for synset in wordnet.synsets(keyword):
                    for lemma in synset.lemmas():
                        synonyms.add(lemma.name().replace('_', ' '))

                synonym_map[keyword] = synonyms

            logger.info(f"Synonyms expanded for {len(synonym_map)} keywords")
            return synonym_map
        except Exception as e:
            logger.error(f"Error expanding synonyms: {e}")
            return {kw: set() for kw in keywords}

    @staticmethod
    def extract_concepts(text: str) -> List[str]:
        """Extract key concepts from text (longer phrases)"""
        try:
            sentences = [s.strip() for s in text.split('.') if s.strip()]
            concepts = []

            for sentence in sentences:
                # Extract noun phrases (simplified)
                words = KeywordExtractor.tokenize(sentence)
                if len(words) >= 2:
                    concepts.append(' '.join(words[:5]))

            # Remove duplicates
            concepts = list(set(concepts))
            logger.info(f"Concepts extracted: {len(concepts)}")
            return concepts[:10]  # Return top 10
        except Exception as e:
            logger.error(f"Error extracting concepts: {e}")
            return []
