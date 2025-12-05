import re
import logging
from typing import Dict, List, Optional, Any
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize
import spacy

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NLPEngine:
    def __init__(self):
        """Initialize NLP components for text processing and summarization"""
        self.device = 0 if torch.cuda.is_available() else -1
        self.summarizer = None
        self.nlp = None
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize NLP models and components - lazy loading"""
        try:
            # Mark as not initialized - will load on first use
            self._nlp_initialized = False
            logger.info("NLP engine configured for lazy initialization")
            
            # Initialize summarization pipeline with a lightweight model
            logger.info("Loading summarization model...")
            self.summarizer = pipeline(
                "summarization",
                model="facebook/bart-large-cnn",
                device=self.device,
                max_length=150,
                min_length=30,
                do_sample=False
            )
            
            # Load spaCy model for NER and text processing
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                logger.warning("spaCy English model not found. Install with: python -m spacy download en_core_web_sm")
                self.nlp = None
            
            logger.info("NLP engine initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize NLP engine: {e}")
            self.summarizer = None
            self.nlp = None
    
    def clean_text_for_nlp(self, text: str) -> str:
        """Clean and preprocess text for NLP processing"""
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\:\;\-\(\)]', ' ', text)
        
        # Fix common OCR errors in Hindi/English mixed text
        text = re.sub(r'\b\d+\.\s*', '', text)  # Remove numbering
        text = re.sub(r'\([^)]*\)', '', text)   # Remove parenthetical content
        
        return text.strip()
    
    def _ensure_nlp_initialized(self):
        """Ensure NLP components are initialized"""
        if not self._nlp_initialized:
            try:
                logger.info("Initializing NLP components...")

                # Download required NLTK data
                try:
                    nltk.data.find('tokenizers/punkt')
                except LookupError:
                    nltk.download('punkt')

                try:
                    nltk.data.find('corpora/stopwords')
                except LookupError:
                    nltk.download('stopwords')

                # Initialize spaCy
                try:
                    self.nlp = spacy.load("en_core_web_sm")
                except OSError:
                    logger.warning("spaCy English model not available")
                    self.nlp = None

                # Initialize summarizer
                try:
                    self.summarizer = pipeline(
                        "summarization",
                        model="facebook/bart-large-cnn",
                        device=self.device,
                        max_length=150,
                        min_length=30,
                        do_sample=False
                    )
                except Exception as e:
                    logger.warning(f"Summarizer initialization failed: {e}")
                    self.summarizer = None

                self._nlp_initialized = True
                logger.info("NLP components initialized successfully")

            except Exception as e:
                logger.error(f"NLP initialization failed: {e}")
                self._nlp_initialized = True  # Don't retry

    def extract_key_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities from text using spaCy"""
        entities = {
            'PERSON': [],
            'ORG': [],
            'GPE': [],  # Geopolitical entities (cities, countries)
            'DATE': [],
            'TIME': [],
            'MONEY': []
        }

        if not text:
            return entities

        # Ensure NLP is initialized
        self._ensure_nlp_initialized()

        if not self.nlp:
            return entities

        try:
            doc = self.nlp(text)
            for ent in doc.ents:
                if ent.label_ in entities:
                    entities[ent.label_].append(ent.text.strip())

            # Remove duplicates
            for key in entities:
                entities[key] = list(set(entities[key]))

        except Exception as e:
            logger.error(f"Entity extraction failed: {e}")

        return entities
    
    def summarize_incident(self, incident_text: str, max_length: int = 150) -> str:
        """Generate a summary of the incident description"""
        if not incident_text:
            return "No incident description available"

        # Ensure NLP is initialized
        self._ensure_nlp_initialized()

        if not self.summarizer:
            return self._fallback_summary(incident_text)

        try:
            # Clean and prepare text
            clean_text = self.clean_text_for_nlp(incident_text)

            # Skip if text is too short
            if len(clean_text.split()) < 20:
                return clean_text[:200] + "..." if len(clean_text) > 200 else clean_text

            # Truncate if too long for the model
            if len(clean_text) > 1024:
                clean_text = clean_text[:1024]

            # Generate summary
            summary = self.summarizer(
                clean_text,
                max_length=min(max_length, len(clean_text.split()) // 2),
                min_length=min(30, len(clean_text.split()) // 4),
                do_sample=False
            )

            return summary[0]['summary_text'] if summary else self._fallback_summary(incident_text)

        except Exception as e:
            logger.error(f"Summarization failed: {e}")
            return self._fallback_summary(incident_text)
    
    def _fallback_summary(self, text: str) -> str:
        """Fallback summary method using simple text processing"""
        if not text:
            return "No incident description available"
        
        try:
            # Get first few sentences
            sentences = sent_tokenize(text)
            if len(sentences) <= 2:
                return text[:200] + "..." if len(text) > 200 else text
            
            # Take first 2-3 sentences or up to 200 characters
            summary = ""
            for sentence in sentences[:3]:
                if len(summary + sentence) <= 200:
                    summary += sentence + " "
                else:
                    break
            
            return summary.strip() or text[:200] + "..."
            
        except Exception as e:
            logger.error(f"Fallback summary failed: {e}")
            return text[:200] + "..." if len(text) > 200 else text
    
    def extract_key_information(self, text: str) -> Dict[str, Any]:
        """Extract key information using NLP techniques"""
        try:
            result = {
                'entities': self.extract_key_entities(text),
                'summary': self.summarize_incident(text),
                'key_phrases': self._extract_key_phrases(text),
                'sentiment': self._analyze_sentiment(text)
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Key information extraction failed: {e}")
            return {
                'entities': {},
                'summary': self._fallback_summary(text),
                'key_phrases': [],
                'sentiment': 'neutral'
            }
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases from text"""
        if not text:
            return []
        
        try:
            # Simple keyword extraction based on frequency and importance
            words = word_tokenize(text.lower())
            stop_words = set(stopwords.words('english'))
            
            # Filter out stop words and short words
            keywords = [word for word in words if word.isalpha() and len(word) > 3 and word not in stop_words]
            
            # Get most frequent words
            from collections import Counter
            word_freq = Counter(keywords)
            
            # Return top 10 most frequent words
            return [word for word, freq in word_freq.most_common(10)]
            
        except Exception as e:
            logger.error(f"Key phrase extraction failed: {e}")
            return []
    
    def _analyze_sentiment(self, text: str) -> str:
        """Simple sentiment analysis"""
        if not text:
            return 'neutral'
        
        try:
            # Simple rule-based sentiment analysis
            negative_words = ['fraud', 'theft', 'murder', 'assault', 'robbery', 'cheating', 'criminal']
            positive_words = ['resolved', 'recovered', 'found', 'helped']
            
            text_lower = text.lower()
            neg_count = sum(1 for word in negative_words if word in text_lower)
            pos_count = sum(1 for word in positive_words if word in text_lower)
            
            if neg_count > pos_count:
                return 'negative'
            elif pos_count > neg_count:
                return 'positive'
            else:
                return 'neutral'
                
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return 'neutral'

# Global NLP engine instance - lazy initialization
_nlp_engine = None

def get_nlp_engine():
    """Get NLP engine instance with lazy initialization"""
    global _nlp_engine
    if _nlp_engine is None:
        try:
            _nlp_engine = NLPEngine()
        except Exception as e:
            logger.error(f"Failed to initialize NLP engine: {e}")
            # Return a fallback that provides basic functionality
            class FallbackNLPEngine:
                def summarize_incident(self, text: str) -> str:
                    return text[:200] + "..." if len(text) > 200 else text

                def extract_key_entities(self, text: str) -> Dict[str, List[str]]:
                    return {"PERSON": [], "ORG": [], "GPE": [], "DATE": []}

                def extract_key_information(self, text: str) -> Dict[str, Any]:
                    return {
                        'entities': self.extract_key_entities(text),
                        'summary': self.summarize_incident(text),
                        'key_phrases': [],
                        'sentiment': 'neutral'
                    }
            _nlp_engine = FallbackNLPEngine()
    return _nlp_engine

def summarize_text(text: str) -> str:
    """Convenience function for text summarization"""
    return get_nlp_engine().summarize_incident(text)

def extract_entities(text: str) -> Dict[str, List[str]]:
    """Convenience function for entity extraction"""
    return get_nlp_engine().extract_key_entities(text)

def analyze_text(text: str) -> Dict[str, Any]:
    """Convenience function for comprehensive text analysis"""
    return get_nlp_engine().extract_key_information(text)