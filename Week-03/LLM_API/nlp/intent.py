from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import numpy as np
import pickle
import os

class IntentClassifier:
    def __init__(self):
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000, stop_words='english')),
            ('clf', LogisticRegression(max_iter=1000))
        ])
        self.trained = False
        self.intents = []
    
    def get_training_data(self):
        """Define training data for intent classification"""
        # General purpose training data
        training_data = [
            # Greeting intent
            ("hello", "greeting"),
            ("hi", "greeting"),
            ("hey", "greeting"),
            ("good morning", "greeting"),
            ("good afternoon", "greeting"),
            ("good evening", "greeting"),
            ("how are you", "greeting"),
            ("what's up", "greeting"),
            
            # Information request
            ("what is", "information"),
            ("tell me about", "information"),
            ("explain", "information"),
            ("describe", "information"),
            ("what are", "information"),
            ("define", "information"),
            ("what does", "information"),
            ("how does", "information"),
            
            # Help intent
            ("help", "help"),
            ("assist", "help"),
            ("support", "help"),
            ("i need help", "help"),
            ("can you help", "help"),
            ("help me", "help"),
            
            # Goodbye intent
            ("bye", "goodbye"),
            ("goodbye", "goodbye"),
            ("see you", "goodbye"),
            ("thanks", "goodbye"),
            ("thank you", "goodbye"),
            ("thanks for your help", "goodbye"),
            
            # Question intent
            ("how", "question"),
            ("why", "question"),
            ("when", "question"),
            ("where", "question"),
            ("who", "question"),
            ("which", "question"),
            ("what", "question"),
            
            # Request intent
            ("i want", "request"),
            ("i need", "request"),
            ("please", "request"),
            ("can you", "request"),
            ("would you", "request"),
            ("could you", "request"),
            
            # Joke intent
            ("joke", "joke"),
            ("tell me a joke", "joke"),
            ("make me laugh", "joke"),
            ("funny", "joke"),
            ("humor", "joke"),
        ]
        
        return training_data
    
    def train(self):
        """Train the intent classifier"""
        training_data = self.get_training_data()
        
        if not training_data:
            print("No training data available")
            return
        
        texts = [item[0] for item in training_data]
        labels = [item[1] for item in training_data]
        
        # Get unique intents
        self.intents = list(set(labels))
        
        # Train the pipeline
        self.pipeline.fit(texts, labels)
        self.trained = True
        print(f"Intent classifier trained with {len(self.intents)} intents: {self.intents}")
    
    def classify(self, text):
        """Classify intent of given text"""
        if not self.trained:
            self.train()
        
        # Predict intent
        intent = self.pipeline.predict([text])[0]
        
        # Get prediction probability
        probabilities = self.pipeline.predict_proba([text])[0]
        confidence = max(probabilities)
        
        # Get top 3 intents
        top_indices = np.argsort(probabilities)[-3:][::-1]
        top_intents = [
            {
                'intent': self.pipeline.named_steps['clf'].classes_[idx],
                'confidence': float(probabilities[idx])
            }
            for idx in top_indices
        ]
        
        return {
            'intent': intent,
            'confidence': float(confidence),
            'top_intents': top_intents
        }