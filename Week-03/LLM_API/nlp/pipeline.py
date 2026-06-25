from .preprocess import TextPreprocessor
from .tfidf import TFIDFExtractor
from .intent import IntentClassifier
from .ner import NamedEntityRecognizer

class NLPPipeline:
    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.tfidf_extractor = TFIDFExtractor()
        self.intent_classifier = IntentClassifier()
        self.ner_recognizer = NamedEntityRecognizer()
        
        # Train the intent classifier on initialization
        self.intent_classifier.train()
    
    def process(self, text: str) -> dict:
        """
        Process text through the complete NLP pipeline
        """
        # Step 1: Preprocess
        preprocessed = self.preprocessor.preprocess(text)
        
        # Step 2: Intent classification
        intent_result = self.intent_classifier.classify(preprocessed['cleaned_no_stop'])
        
        # Step 3: Named Entity Recognition
        entities = self.ner_recognizer.extract_entities(text)
        entities_summary = self.ner_recognizer.get_entities_summary(text)
        
        # Step 4: Extract keywords (if TF-IDF is fitted)
        keywords = []
        try:
            keywords = self.tfidf_extractor.extract_keywords(preprocessed['cleaned_no_stop'])
        except:
            # If not fitted, skip TF-IDF
            pass
        
        return {
            'processed_text': preprocessed['cleaned_no_stop'],
            'tokens': preprocessed['tokens'],
            'intent': intent_result['intent'],
            'confidence': intent_result['confidence'],
            'top_intents': intent_result.get('top_intents', []),
            'entities': entities,
            'entities_summary': entities_summary,
            'keywords': keywords
        }