import re
import string
from typing import List

class TextPreprocessor:
    def __init__(self):
        self.stopwords = self._get_stopwords()
    
    def _get_stopwords(self):
        """Get a basic list of stopwords"""
        return {
            'a', 'an', 'the', 'and', 'or', 'but', 'for', 'nor', 'on', 'at', 
            'to', 'by', 'in', 'of', 'with', 'without', 'about', 'as', 'so',
            'i', 'you', 'he', 'she', 'it', 'we', 'they', 'them', 'us', 'our',
            'is', 'am', 'are', 'was', 'were', 'be', 'been', 'being'
        }
    
    def clean_text(self, text: str) -> str:
        """
        Clean and preprocess text
        """
        # Convert to lowercase
        text = text.lower()
        
        # Remove punctuation
        text = text.translate(str.maketrans('', '', string.punctuation))
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove numbers (optional)
        text = re.sub(r'\d+', '', text)
        
        return text
    
    def remove_stopwords(self, text: str) -> str:
        """Remove stopwords from text"""
        words = text.split()
        filtered_words = [word for word in words if word not in self.stopwords]
        return ' '.join(filtered_words)
    
    def tokenize(self, text: str) -> List[str]:
        """Tokenize text into words"""
        return text.split()
    
    def preprocess(self, text: str) -> dict:
        """
        Complete preprocessing pipeline
        Returns both cleaned text and tokens
        """
        # Clean text
        cleaned = self.clean_text(text)
        
        # Remove stopwords
        cleaned_no_stop = self.remove_stopwords(cleaned)
        
        # Tokenize
        tokens = self.tokenize(cleaned_no_stop)
        
        return {
            'original': text,
            'cleaned': cleaned,
            'cleaned_no_stop': cleaned_no_stop,
            'tokens': tokens
        }