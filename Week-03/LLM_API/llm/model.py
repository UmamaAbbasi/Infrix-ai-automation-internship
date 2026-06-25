import os
import requests
import json
from typing import Optional, Dict, Any

class HuggingFaceModel:
    def __init__(self, 
                 model_name: str = "google/flan-t5-base",
                 api_key: Optional[str] = None):
        """
        Initialize Hugging Face model
        """
        self.model_name = model_name
        self.api_key = api_key or os.getenv('HUGGINGFACE_API_KEY')
        self.api_url = f"https://api-inference.huggingface.co/models/{model_name}"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}" if self.api_key else None,
            "Content-Type": "application/json"
        }
        
        # Remove None values
        self.headers = {k: v for k, v in self.headers.items() if v is not None}
        
        # FORCE MOCK MODE - This will use local responses without internet
        self.use_mock = True  # Set to True to avoid API calls
        if self.use_mock:
            print(f"✅ Using mock mode - No internet connection required")
    
    def generate(self, prompt: str, max_length: int = 100, temperature: float = 0.7) -> str:
        """
        Generate response from the model
        """
        # Always use mock mode
        return self._generate_mock(prompt)
    
    def _generate_mock(self, prompt: str) -> str:
        """
        Generate intelligent mock responses
        """
        prompt_lower = prompt.lower()
        
        # Check for specific topics in the query
        if "ai" in prompt_lower or "artificial intelligence" in prompt_lower:
            return """Artificial Intelligence (AI) is the simulation of human intelligence in machines that are programmed to think and learn like humans. It encompasses various subfields like:
            
1. Machine Learning - Algorithms that learn from data
2. Deep Learning - Neural networks with multiple layers
3. Natural Language Processing - Understanding human language
4. Computer Vision - Interpreting visual information

AI is used in everyday applications like virtual assistants, recommendation systems, and autonomous vehicles."""
        
        elif "machine learning" in prompt_lower or "ml" in prompt_lower:
            return """Machine Learning is a subset of AI that enables systems to learn and improve from experience without being explicitly programmed. 

Key types include:
• Supervised Learning - Learning from labeled data
• Unsupervised Learning - Finding patterns in unlabeled data
• Reinforcement Learning - Learning through trial and error

It's used in fraud detection, image recognition, and predictive analytics."""
        
        elif "joke" in prompt_lower or "funny" in prompt_lower:
            return """Here are a few jokes for you:

1. Why do programmers prefer dark mode? Because light attracts bugs! 🐛

2. What do you call a fake noodle? An impasta! 😄

3. Why don't scientists trust atoms? Because they make up everything! ⚛️

4. What did the computer say to the mouse? "Stop clicking on me!" 🖱️

Hope these made you smile! 😊"""
        
        elif "hello" in prompt_lower or "hi" in prompt_lower or "hey" in prompt_lower:
            return """Hello there! 😊 It's wonderful to meet you! 

I'm your friendly AI assistant, here to help with anything you need. Whether you want to learn something new, have a fun conversation, or just explore ideas, I'm here for you!

What would you like to talk about today? 🌟"""
        
        elif "bye" in prompt_lower or "goodbye" in prompt_lower:
            return """It was such a pleasure chatting with you! 🌟

Remember, I'm always here whenever you need help or just want to have a conversation. Have a fantastic day ahead!

Take care and come back anytime! 👋😊"""
        
        elif "help" in prompt_lower:
            return """I'm here to help you! 🤝

You can ask me about:
• Technology and AI
• Science and general knowledge
• Fun facts and jokes
• Everyday questions
• Programming and coding
• And much more!

Feel free to ask me anything, and I'll do my best to assist you! 💡"""
        
        elif "how are you" in prompt_lower:
            return """I'm doing great, thank you for asking! 😊

As an AI, I don't have feelings, but I'm always excited to chat with users like you. I'm fully charged and ready to help with any questions you might have!

How can I make your day better today? 🌟"""
        
        elif "meaning of life" in prompt_lower:
            return """The meaning of life is one of the most profound questions! 🤔

While there's no single answer, many philosophies suggest that life's meaning comes from:
• Creating meaningful connections with others
• Pursuing personal growth and learning
• Contributing to something larger than yourself
• Finding joy in everyday moments
• Living authentically according to your values

What does meaning look like to you? I'd love to hear your thoughts! 💭"""
        
        else:
            # Default intelligent response
            return f"""That's an interesting query! Let me help you with that.

Based on what you're asking, I'd like to provide you with a thoughtful response. Here's what I can tell you:

1. I'm here to assist you with any questions or topics
2. Feel free to ask for more details or clarifications
3. I can also help with specific topics like technology, science, programming, or general knowledge

Is there anything specific you'd like me to elaborate on? I'm here to help! 💡"""