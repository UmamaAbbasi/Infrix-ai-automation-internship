"""
Resume Text Extractor - Extracts text from various resume formats
Supports: PDF, DOCX, TXT
"""

import os
import re
import json
import PyPDF2
import pdfplumber
from docx import Document
import ollama
import config


class ResumeParser:
    """Class to extract text from different resume formats"""
    
    def __init__(self, file_path):
        self.file_path = file_path
        self.extension = os.path.splitext(file_path)[1].lower()
        self.text = ""
    
    def extract_text(self):
        """Extract text based on file extension"""
        if self.extension == '.pdf':
            return self._extract_pdf()
        elif self.extension == '.docx':
            return self._extract_docx()
        elif self.extension == '.txt':
            return self._extract_txt()
        else:
            raise ValueError(f"Unsupported file format: {self.extension}")
    
    def _extract_pdf(self):
        """Extract text from PDF using multiple methods"""
        try:
            with pdfplumber.open(self.file_path) as pdf:
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() or ""
            if text.strip():
                return text.strip()
        except:
            pass
        
        try:
            with open(self.file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() or ""
            return text.strip()
        except Exception as e:
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    def _extract_docx(self):
        """Extract text from DOCX file"""
        try:
            doc = Document(self.file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Failed to extract text from DOCX: {str(e)}")
    
    def _extract_txt(self):
        """Extract text from TXT file"""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except Exception as e:
            raise Exception(f"Failed to extract text from TXT: {str(e)}")

    @staticmethod
    def clean_text(text):
        """Clean extracted text"""
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[^\w\s@\.\-\(\)\/:,]', '', text)
        return text.strip()


class ResumeAnalyzer:
    """Analyzes resume using Ollama LLM"""
    
    def __init__(self):
        self.model = config.OLLAMA_MODEL
    
    def analyze_resume(self, resume_text):
        """Send resume to LLM and get structured analysis"""
        try:
            # Create a simpler prompt that asks for JSON
            prompt = f"""Extract the following information from this resume and return ONLY valid JSON format:

Resume:
{resume_text[:6000]}

Return JSON with these exact fields:
- name: Full name
- email: Email address
- phone: Phone number
- total_experience_years: Number as string (e.g., "5")
- skills: List of skills (array)
- education: List of education (array)
- current_designation: Current job title
- company: Current company name
- key_achievements: List of achievements (array)

Example format:
{{"name":"John Doe","email":"john@email.com","phone":"123-456-7890","total_experience_years":"5","skills":["Python","ML"],"education":["BS CS"],"current_designation":"Engineer","company":"Google","key_achievements":["Achievement 1"]}}

Return ONLY the JSON, no other text."""
            
            # Call Ollama
            response = ollama.chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a resume parser. Always respond with valid JSON only. Never add explanations, markdown, or any other text."},
                    {"role": "user", "content": prompt}
                ]
            )
            
            # Extract response
            result_text = response['message']['content']
            
            # Clean and parse JSON
            cleaned_text = self._clean_json(result_text)
            result = json.loads(cleaned_text)
            
            # Calculate score
            result['score'] = self._calculate_score(result)
            result['eligible'] = self._check_eligibility(result)
            
            return result
            
        except json.JSONDecodeError as e:
            print(f"  ⚠️  JSON Parse Error: {e}")
            print(f"  📝 Response preview: {result_text[:200]}...")
            return self._get_fallback_response(resume_text)
        except Exception as e:
            print(f"  ⚠️  Analysis Error: {str(e)}")
            return self._get_fallback_response(resume_text)
    
    def _clean_json(self, text):
        """Clean JSON response from LLM"""
        # Remove markdown code blocks
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        # Try to find JSON structure
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            text = json_match.group()
        
        # Remove newlines and extra spaces within the JSON
        text = re.sub(r'\s+', ' ', text)
        
        # Fix common JSON issues
        text = re.sub(r',\s*}', '}', text)  # Remove trailing commas
        text = re.sub(r',\s*]', ']', text)  # Remove trailing commas in arrays
        text = re.sub(r'([{,])\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', text)  # Quote keys
        
        return text
    
    def _calculate_score(self, data):
        """Calculate candidate score based on criteria"""
        score = 0
        max_score = 100
        
        # Skill matching (40 points)
        skills = data.get('skills', [])
        if isinstance(skills, str):
            skills = [skills]
        skills_lower = [s.lower() for s in skills if s]
        
        required_skills = config.JOB_CRITERIA['required_skills']
        preferred_skills = config.JOB_CRITERIA['preferred_skills']
        
        # Required skills - 5 points each (max 25)
        for skill in required_skills:
            if any(skill.lower() in s for s in skills_lower):
                score += 5
        score = min(score, 25)
        
        # Preferred skills - 3 points each (max 15)
        for skill in preferred_skills:
            if any(skill.lower() in s for s in skills_lower):
                score += 3
        score = min(score, 15)
        
        # Experience (25 points)
        try:
            exp_str = str(data.get('total_experience_years', '0'))
            exp_str = re.sub(r'[^0-9.]', '', exp_str)
            exp = float(exp_str) if exp_str else 0
            min_exp = config.JOB_CRITERIA['min_experience_years']
            if exp >= min_exp:
                score += 25
                if exp >= min_exp * 2:
                    score += 10
        except:
            pass
        
        # Education (10 points)
        education = data.get('education', [])
        if isinstance(education, str):
            education = [education]
        edu_text = ' '.join(education).lower()
        if 'bachelor' in edu_text or 'bs' in edu_text or 'b.s' in edu_text:
            score += 10
        if 'master' in edu_text or 'ms' in edu_text or 'm.s' in edu_text:
            score += 5
        if 'phd' in edu_text or 'doctor' in edu_text:
            score += 5
        
        return min(score, max_score)
    
    def _check_eligibility(self, data):
        """Check if candidate is eligible for interview"""
        score = data.get('score', 0)
        return score >= 50
    
    def _get_fallback_response(self, resume_text):
        """Fallback response if LLM fails - try to extract basic info"""
        # Try to find email
        email = "Not found"
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', resume_text)
        if email_match:
            email = email_match.group()
        
        # Try to find phone
        phone = "Not found"
        phone_match = re.search(r'\+?[\d\s\-\(\)]{10,15}', resume_text)
        if phone_match:
            phone = phone_match.group().strip()
        
        # Try to find name (first line)
        name = "Unknown"
        lines = resume_text.split('\n')
        for line in lines[:5]:
            line = line.strip()
            if line and len(line) < 50 and not any(x in line.lower() for x in ['email', 'phone', 'summary', 'skills', 'education', 'experience']):
                name = line
                break
        
        return {
            "name": name,
            "email": email,
            "phone": phone,
            "total_experience_years": "0",
            "skills": ["Information extraction failed"],
            "education": ["Information extraction failed"],
            "current_designation": "Unknown",
            "company": "Unknown",
            "key_achievements": ["Could not extract achievements"],
            "score": 0,
            "eligible": False
        }