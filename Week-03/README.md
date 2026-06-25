# 🤖 AI Assistant - NLP + LLM API

## 📋 Project Overview

This project demonstrates the development of a simple AI-powered chatbot that combines traditional Natural Language Processing (NLP) techniques with Large Language Models (LLMs). The system processes user queries, performs text preprocessing, intent detection, named entity recognition (NER), and generates intelligent responses.

### ✨ Features

- **Text Preprocessing** - Cleaning, tokenization, and stopword removal
- **TF-IDF Feature Extraction** - Keyword detection and feature engineering
- **Intent Classification** - Detects user intent from queries using machine learning
- **Named Entity Recognition** - Extracts entities (names, dates, locations, etc.)
- **Prompt Engineering** - Builds structured prompts for LLM
- **Hugging Face Integration** - Connects to Hugging Face Inference API
- **Mock Mode** - Works offline without API key for testing
- **Interactive Chat Interface** - Beautiful, responsive UI
- **REST API** - Flask-based API endpoints

---

## 🏗️ Project Structure

LLM_API/
│
├── app.py # Main Flask application
├── requirements.txt # Python dependencies
├── training_data.txt # Training data for intent classifier
├── .env # Environment variables (API keys)
│
├── nlp/ # NLP Module
│ ├── init.py
│ ├── preprocess.py # Text preprocessing
│ ├── tfidf.py # TF-IDF feature extraction
│ ├── intent.py # Intent classification
│ ├── ner.py # Named Entity Recognition
│ └── pipeline.py # Complete NLP pipeline
│
├── llm/ # LLM Module
│ ├── init.py
│ ├── model.py # Hugging Face API integration
│ ├── prompt_builder.py # Prompt engineering
│ └── generator.py # Response generation
│
└── templates/
└── index.html # Chat interface


---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8** or higher
- **pip** (Python package manager)
- **Git** (optional, for version control)

### Installation Steps

#### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd Week-03/LLM_API

2. Create a Virtual Environment

# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate

3. Install Dependencies

pip install -r requirements.txt

4. Set Up Environment Variables
Create a .env file in the LLM_API folder:

env
HUGGINGFACE_API_KEY=your_huggingface_api_key_here
Or set it directly (Windows PowerShell):

powershell
$env:HUGGINGFACE_API_KEY = "your_huggingface_api_key_here"
5. Run the Application
bash
python app.py
6. Open in Browser
text
http://127.0.0.1:5000/chat
🔧 API Endpoints
Endpoint	Method	Description
/	GET	API information and available endpoints
/chat	GET	Interactive chat interface
/query	POST	Send a query and get AI response
/health	GET	Health check endpoint
Example API Request
bash
curl -X POST http://127.0.0.1:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is artificial intelligence?"}'
Example API Response
json
{
  "query": "What is artificial intelligence?",
  "response": "Artificial Intelligence (AI) is the simulation of human intelligence in machines...",
  "intent": "information",
  "entities": [],
  "confidence": 0.85
}
🧠 How It Works
Workflow Diagram
text
User Query
    │
    ▼
Text Preprocessing
    │
    ▼
Intent Detection
    │
    ▼
Named Entity Recognition
    │
    ▼
Prompt Builder
    │
    ▼
LLM API / Mock Mode
    │
    ▼
Generated Response
NLP Pipeline Components
Preprocessing: Cleans text, removes stopwords, tokenizes

Intent Classification: Identifies user intent (greeting, question, help, etc.)

Named Entity Recognition: Extracts entities like names, dates, locations

TF-IDF: Extracts keywords and important terms

LLM Integration
Hugging Face API: Uses models like google/flan-t5-base

Mock Mode: Works offline with intelligent mock responses

Prompt Engineering: Optimized prompts for better responses

🎨 User Interface Features
✅ Modern gradient design

✅ Animated message transitions

✅ Timestamps on messages

✅ Quick action buttons

✅ Typing indicators

✅ Error handling

✅ Responsive mobile design

Quick Action Buttons
Button	Function
👋 Hello	Starts a conversation
🤔 What is AI?	Gets information about AI
🆘 Help	Shows available features
😄 Joke	Tells a joke
👋 Bye	Ends the conversation

👨‍💻 Author
Name: Umama Abbasi

Training: Infrix AI Automation Internship - Week 3

Course: LLM API with NLP Pipeline







