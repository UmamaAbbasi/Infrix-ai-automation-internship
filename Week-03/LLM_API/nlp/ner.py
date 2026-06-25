import re
from typing import List, Dict, Any

class NamedEntityRecognizer:
    def __init__(self):
        self.entity_patterns = self._get_entity_patterns()
    
    def _get_entity_patterns(self):
        """Define entity extraction patterns using regex"""
        return {
            'PERSON': [
                r'\b[A-Z][a-z]+ [A-Z][a-z]+\b',  # Two capitalized words
                r'\bMr\. [A-Z][a-z]+\b',
                r'\bMs\. [A-Z][a-z]+\b',
                r'\bDr\. [A-Z][a-z]+\b',
            ],
            'LOCATION': [
                r'\b[A-Z][a-z]+ City\b',
                r'\b[A-Z][a-z]+ (State|Country)\b',
                r'\bin [A-Z][a-z]+\b',
                r'\bat [A-Z][a-z]+\b',
            ],
            'DATE': [
                r'\b\d{1,2}/\d{1,2}/\d{2,4}\b',  # MM/DD/YYYY
                r'\b\d{1,2}-\d{1,2}-\d{2,4}\b',  # MM-DD-YYYY
                r'\b(January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2},? \d{4}\b',
                r'\b\d{1,2}(st|nd|rd|th) (January|February|March|April|May|June|July|August|September|October|November|December)\b',
            ],
            'TIME': [
                r'\b\d{1,2}:\d{2} (AM|PM)\b',
                r'\b\d{1,2}:\d{2}\b',
            ],
            'EMAIL': [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            ],
            'PHONE': [
                r'\b\d{3}-\d{3}-\d{4}\b',
                r'\b\(\d{3}\) \d{3}-\d{4}\b',
                r'\b\d{10}\b',
            ],
            'URL': [
                r'https?://[^\s]+',
                r'www\.[^\s]+',
            ],
            'PRODUCT': [
                r'\b[A-Z][A-Z0-9]+\b',  # All caps product codes
                r'\b[A-Z][a-z]+ [A-Z][a-z]+\b',  # Product name with two capitals
            ],
            'QUANTITY': [
                r'\b\d+ (kg|g|lb|lbs|oz|ml|l|cm|m|km)\b',
                r'\b\d+\.\d+ (kg|g|lb|lbs|oz|ml|l|cm|m|km)\b',
            ],
            'MONEY': [
                r'\$\d+(\.\d{2})?',
                r'\d+ (dollars|USD|EUR|GBP)',
            ],
        }
    
    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """Extract entities from text using regex patterns"""
        entities = []
        
        for entity_type, patterns in self.entity_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text)
                for match in matches:
                    entity = {
                        'type': entity_type,
                        'text': match.group(),
                        'start': match.start(),
                        'end': match.end()
                    }
                    entities.append(entity)
        
        # Remove duplicates based on text and type
        unique_entities = []
        seen = set()
        for entity in entities:
            key = f"{entity['type']}_{entity['text']}"
            if key not in seen:
                seen.add(key)
                unique_entities.append(entity)
        
        return unique_entities
    
    def get_entities_summary(self, text: str) -> Dict[str, List[str]]:
        """Get a summary of entities grouped by type"""
        entities = self.extract_entities(text)
        
        summary = {}
        for entity in entities:
            entity_type = entity['type']
            entity_text = entity['text']
            
            if entity_type not in summary:
                summary[entity_type] = []
            
            if entity_text not in summary[entity_type]:
                summary[entity_type].append(entity_text)
        
        return summary