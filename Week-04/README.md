# 📄 Resume Analyzer - Week 04 Task

## 🎯 Project Overview
This project is a smart **Resume Analyzer** application that uses a locally hosted Large Language Model (Ollama) to automatically extract and evaluate candidate information from resumes. It helps in shortlisting candidates for interviews based on predefined job criteria.

## 🛠️ Technologies Used
*   **Python 3.13**: Core programming language.
*   **Ollama**: For running the LLM (llama3.2) locally.
*   **Streamlit**: To create an interactive web interface for users.
*   **Libraries**: `pypdf2`, `pdfplumber`, `python-docx` for text extraction; `openpyxl` for Excel report generation.

## ✨ Key Features
*   **Multi-format Support**: Upload resumes in `.pdf`, `.docx`, or `.txt` format.
*   **Automated Information Extraction**: Extracts key details like name, email, skills, experience, and education using an LLM.
*   **Intelligent Scoring**: Calculates a match score (0-100%) based on skills, experience, and education against job criteria.
*   **Batch Processing**: Analyze multiple resumes simultaneously.
*   **Interactive Dashboard**: View results in a clean, tabbed interface (All, Eligible, Not Eligible).
*   **Excel Report Generation**: Download a detailed, formatted report with color-coded eligibility status.

## 🚀 How to Run the Application
Follow these steps to run the application on your local machine:

### Prerequisites
*   **Python 3.13** installed.
*   **Ollama** installed and running on your system.
*   **Ollama Model**: Pull the `llama3.2` model.
    ```bash
    ollama pull llama3.2

Installation & Setup
Clone the repository (if you haven't already).

Navigate to the project directory:

cd Week-04/resume-analyzer

Install the required Python packages:

pip install -r requirements.txt

Running the Application
You have two options to run the application:

Option 1: Run the Terminal Version
bash
python app.py
Place your resume files in the resumes/ folder.

Results and the Excel report will be generated in the terminal and output/ folder.

Option 2: Run the Streamlit Web App (Recommended)
bash
streamlit run streamlit_app.py
This will open a beautiful web interface in your browser where you can upload files, view results interactively, and download reports with a single click.

📁 Project Structure
text
Week-04/resume-analyzer/
├── app.py                 # Terminal-based application
├── streamlit_app.py       # Web-based application (Streamlit)
├── resume_analyzer.py     # Core logic for text extraction and LLM analysis
├── excel_generator.py     # Logic for generating Excel reports
├── config.py              # Configuration settings (model, paths, criteria)
├── requirements.txt       # List of Python dependencies
├── resumes/               # Folder for input resumes (for terminal version)
└── output/                # Folder where Excel reports are saved
💡 How It Works
Upload/Place Resumes: Provide resumes in the supported formats.

Extract Text: The tool extracts raw text from the uploaded files.

LLM Analysis: The text is sent to the Ollama LLM, which extracts structured information (Name, Skills, etc.) in JSON format.

Scoring & Filtering: The extracted data is scored against your configured job criteria. A candidate is marked as Eligible if their score is 50% or higher.

Report Generation: All results are compiled into a downloadable Excel file.

🤝 Contributing
This is a task for my internship. Feedback and suggestions are welcome! Please feel free to open an issue or submit a pull request.

🙏 Acknowledgments
Infrix for providing this internship opportunity.

The open-source community for tools like Ollama, Streamlit, and Python libraries.