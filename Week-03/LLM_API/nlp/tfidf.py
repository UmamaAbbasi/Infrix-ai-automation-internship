from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
import pickle
import os

class TFIDFExtractor:
    def __init__(self, max_features=1000):
        self.vectorizer = TfidfVectorizer(
            max_features=max_features,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.fitted = False
    
    def fit(self, texts):
        """Fit the TF-IDF vectorizer on training texts"""
        self.vectorizer.fit(texts)
        self.fitted = True
    
    def transform(self, text):
        """Transform a single text to TF-IDF features"""
        if not self.fitted:
            raise ValueError("Vectorizer not fitted yet!")
        
        # Handle single text
        if isinstance(text, str):
            text = [text]
        
        features = self.vectorizer.transform(text)
        return features
    
    def get_feature_names(self):
        """Get feature names"""
        return self.vectorizer.get_feature_names_out()
    
    def extract_keywords(self, text, top_n=5):
        """Extract top keywords using TF-IDF"""
        if not self.fitted:
            raise ValueError("Vectorizer not fitted yet!")
        
        features = self.transform(text)
        feature_array = features.toarray()[0]
        
        # Get top N features
        top_indices = np.argsort(feature_array)[-top_n:][::-1]
        feature_names = self.get_feature_names()
        
        keywords = []
        for idx in top_indices:
            if feature_array[idx] > 0:
                keywords.append({
                    'word': feature_names[idx],
                    'score': float(feature_array[idx])
                })
        
        return keywords