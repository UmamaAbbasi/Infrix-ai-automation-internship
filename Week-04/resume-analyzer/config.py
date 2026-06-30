"""
Configuration settings for Resume Analyzer
"""

# Ollama settings
OLLAMA_MODEL = "llama3.2"  # or "mistral", "llama3.2:latest"
OLLAMA_HOST = "http://localhost:11434"

# File paths
RESUME_FOLDER = "resumes/"
OUTPUT_FOLDER = "output/"
OUTPUT_EXCEL = "resume_analysis_report.xlsx"

# Job criteria for eligibility
JOB_CRITERIA = {
    "required_skills": ["Python", "Machine Learning", "NLP", "Data Analysis"],
    "preferred_skills": ["Deep Learning", "LLM", "PyTorch", "TensorFlow"],
    "min_experience_years": 2,
    "required_degree": "Bachelor's in Computer Science or related"
}

# Prompt template for LLM
ANALYSIS_PROMPT = """
You are an expert HR resume analyzer. Analyze the following resume and extract the following information in JSON format:

{
    "name": "Full name of candidate",
    "email": "Email address",
    "phone": "Phone number",
    "total_experience_years": "Total years of professional experience (numeric only)",
    "skills": ["List of all technical and soft skills mentioned"],
    "education": ["List of all degrees and educational qualifications"],
    "current_designation": "Current job title",
    "company": "Current company name",
    "key_achievements": ["List of key achievements from resume"]
}

Resume text:
{resume_text}

Return ONLY valid JSON format, no other text.
"""