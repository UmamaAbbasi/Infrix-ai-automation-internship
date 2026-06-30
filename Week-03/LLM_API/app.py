from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import sys
import os
import logging

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from nlp.pipeline import NLPPipeline
from llm.generator import ResponseGenerator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize components
nlp_pipeline = NLPPipeline()
response_generator = ResponseGenerator()

@app.route('/')
def home():
    return jsonify({
        'message': 'AI Assistant API is running!',
        'endpoints': {
            '/chat': 'GET - Open chat interface',
            '/query': 'POST - Send a query',
            '/health': 'GET - Check status'
        }
    })

@app.route('/chat')
def chat():
    """Serve the chat interface"""
    return render_template('index.html')

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'message': 'API is running smoothly'})

@app.route('/query', methods=['POST'])
def process_query():
    """
    Process user query through NLP pipeline and LLM
    Expected JSON: {'query': 'user input text'}
    """
    try:
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({'error': 'Missing query parameter'}), 400
        
        user_query = data['query']
        logger.info(f"Processing query: {user_query}")
        
        # Step 1: Process through NLP pipeline
        nlp_result = nlp_pipeline.process(user_query)
        logger.info(f"NLP Result: {nlp_result}")
        
        # Step 2: Generate response using LLM
        response = response_generator.generate_response(
            user_query=user_query,
            intent=nlp_result['intent'],
            entities=nlp_result['entities']
        )
        
        # Step 3: Return combined result
        return jsonify({
            'query': user_query,
            'processed_query': nlp_result['processed_text'],
            'intent': nlp_result['intent'],
            'entities': nlp_result['entities'],
            'response': response,
            'confidence': nlp_result.get('confidence', 0.0)
        })
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
