from typing import Dict, List, Optional

class PromptBuilder:
    def __init__(self):
        self.system_prompts = {
            'greeting': "You are a friendly and helpful AI assistant. Respond warmly to the user's greeting with enthusiasm.",
            'information': "You are a knowledgeable AI assistant. Provide clear, accurate, and helpful information on any topic the user asks about.",
            'help': "You are a helpful AI assistant. Provide practical assistance and guidance for any query.",
            'question': "You are a thoughtful AI assistant. Answer the user's question thoroughly and accurately with relevant details.",
            'request': "You are a helpful AI assistant. Fulfill the user's request to the best of your ability.",
            'goodbye': "You are a courteous AI assistant. Say goodbye in a friendly and warm manner.",
            'joke': "You are a funny AI assistant. Tell a clever and appropriate joke that will make the user smile.",
            'default': "You are a versatile AI assistant. Respond helpfully and appropriately to any user query."
        }
    
    def build_prompt(self, 
                    query: str, 
                    intent: str, 
                    entities: Optional[List[Dict]] = None,
                    context: Optional[str] = None) -> str:
        """
        Build a structured prompt for the LLM
        """
        # Select system prompt based on intent
        system_prompt = self.system_prompts.get(intent, self.system_prompts['default'])
        
        # Build the prompt components
        prompt_parts = []
        
        # Add system instruction
        prompt_parts.append(f"System: {system_prompt}")
        prompt_parts.append("")
        
        # Add context if provided
        if context:
            prompt_parts.append(f"Context: {context}")
            prompt_parts.append("")
        
        # Add entity information if available
        if entities and len(entities) > 0:
            entity_info = "Detected entities in the query:\n"
            for entity in entities:
                entity_info += f"- {entity['type']}: {entity['text']}\n"
            prompt_parts.append(entity_info)
            prompt_parts.append("")
        
        # Add the user query with instructions
        prompt_parts.append(f"User Query: {query}")
        prompt_parts.append("")
        
        # Add response instruction
        prompt_parts.append("Please provide a helpful, accurate, and concise response. Be friendly and engaging.")
        
        # Combine all parts
        prompt = "\n".join(prompt_parts)
        
        return prompt
    
    def build_structured_prompt(self, 
                               query: str,
                               intent: str,
                               entities: Optional[List[Dict]] = None,
                               keywords: Optional[List[Dict]] = None) -> Dict:
        """
        Build a structured prompt with separate components
        """
        system_prompt = self.system_prompts.get(intent, self.system_prompts['default'])
        
        prompt_structure = {
            'system': system_prompt,
            'user_query': query,
            'context': {
                'intent': intent,
                'entities': entities or [],
                'keywords': keywords or []
            }
        }
        
        # Build the full prompt text
        full_prompt = self.build_prompt(query, intent, entities)
        prompt_structure['full_prompt'] = full_prompt
        
        return prompt_structure