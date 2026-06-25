from .model import HuggingFaceModel
from .prompt_builder import PromptBuilder
from typing import Dict, List, Optional

class ResponseGenerator:
    def __init__(self, 
                 model_name: str = "google/flan-t5-base",
                 api_key: Optional[str] = None):
        self.model = HuggingFaceModel(model_name, api_key)
        self.prompt_builder = PromptBuilder()
    
    def generate_response(self,
                         user_query: str,
                         intent: str,
                         entities: Optional[List[Dict]] = None,
                         context: Optional[str] = None,
                         max_length: int = 200,
                         temperature: float = 0.7) -> str:
        """
        Generate a response using the LLM
        """
        # Build the prompt
        prompt = self.prompt_builder.build_prompt(
            query=user_query,
            intent=intent,
            entities=entities,
            context=context
        )
        
        # Generate response
        response = self.model.generate(
            prompt=prompt,
            max_length=max_length,
            temperature=temperature
        )
        
        # Clean up the response
        response = self._clean_response(response, prompt)
        
        return response
    
    def _clean_response(self, response: str, prompt: str) -> str:
        """
        Clean and format the generated response
        """
        # Remove the prompt from response if it's included
        if response.startswith(prompt[:50]):
            response = response[len(prompt):].strip()
        
        # Remove any "User:" or "System:" prefixes
        lines = response.split('\n')
        cleaned_lines = []
        for line in lines:
            if not line.startswith('User:') and not line.startswith('System:') and not line.startswith('Context:'):
                cleaned_lines.append(line)
        
        response = '\n'.join(cleaned_lines).strip()
        
        # If response is empty, provide a fallback
        if not response:
            response = "I'm here to help! Could you please rephrase your question or ask me something specific?"
        
        return response
    
    def generate_with_structured_prompt(self,
                                       user_query: str,
                                       intent: str,
                                       entities: Optional[List[Dict]] = None,
                                       keywords: Optional[List[Dict]] = None,
                                       max_length: int = 200,
                                       temperature: float = 0.7) -> Dict:
        """
        Generate response and return structured output with prompt details
        """
        # Build structured prompt
        prompt_structure = self.prompt_builder.build_structured_prompt(
            query=user_query,
            intent=intent,
            entities=entities,
            keywords=keywords
        )
        
        # Generate response
        response = self.model.generate(
            prompt=prompt_structure['full_prompt'],
            max_length=max_length,
            temperature=temperature
        )
        
        # Clean response
        response = self._clean_response(response, prompt_structure['full_prompt'])
        
        return {
            'response': response,
            'prompt_used': prompt_structure['full_prompt'],
            'prompt_components': {
                'system': prompt_structure['system'],
                'context': prompt_structure['context']
            }
        }