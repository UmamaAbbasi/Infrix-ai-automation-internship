"""
Resume Analyzer - Streamlit Web Application
Upload multiple resumes and get analysis with interview eligibility
"""

import os
import re
import json
import tempfile
import streamlit as st
import pandas as pd
from datetime import datetime
import ollama
import config
from resume_analyzer import ResumeParser, ResumeAnalyzer
from excel_generator import ExcelReportGenerator


# Page configuration
st.set_page_config(
    page_title="Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .eligible-box {
        background-color: #d4edda;
        padding: 10px;
        border-radius: 5px;
        border-left: 5px solid #28a745;
    }
    .not-eligible-box {
        background-color: #f8d7da;
        padding: 10px;
        border-radius: 5px;
        border-left: 5px solid #dc3545;
    }
    .score-high {
        color: #28a745;
        font-weight: bold;
        font-size: 1.2rem;
    }
    .score-low {
        color: #dc3545;
        font-weight: bold;
        font-size: 1.2rem;
    }
    .score-medium {
        color: #ffc107;
        font-weight: bold;
        font-size: 1.2rem;
    }
    .stButton button {
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)


def analyze_resume_text(resume_text, model_name):
    """Analyze a single resume using Ollama"""
    try:
        analyzer = ResumeAnalyzer()
        # Override model if specified
        if model_name:
            analyzer.model = model_name
        
        result = analyzer.analyze_resume(resume_text)
        return result
    except Exception as e:
        st.error(f"Error analyzing resume: {str(e)}")
        return None


def process_uploaded_files(uploaded_files, model_name, progress_bar):
    """Process multiple uploaded resume files"""
    results = []
    total_files = len(uploaded_files)
    
    for idx, uploaded_file in enumerate(uploaded_files):
        # Update progress
        progress = (idx + 1) / total_files
        progress_bar.progress(progress, text=f"Processing {uploaded_file.name}...")
        
        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_path = tmp_file.name
            
            # Extract text
            parser = ResumeParser(tmp_path)
            text = parser.extract_text()
            cleaned_text = ResumeParser.clean_text(text)
            
            if not cleaned_text:
                st.warning(f"⚠️ No text extracted from {uploaded_file.name}")
                continue
            
            # Analyze
            result = analyze_resume_text(cleaned_text, model_name)
            
            if result:
                result['filename'] = uploaded_file.name
                results.append(result)
            
            # Clean up temp file
            os.unlink(tmp_path)
            
        except Exception as e:
            st.error(f"Error processing {uploaded_file.name}: {str(e)}")
    
    return results


def generate_excel_report(results):
    """Generate Excel report from results"""
    try:
        # Create output folder if needed
        output_folder = config.OUTPUT_FOLDER
        if output_folder and not os.path.exists(output_folder):
            os.makedirs(output_folder)
        
        generator = ExcelReportGenerator()
        output_path = generator.generate_report(results)
        return output_path
    except Exception as e:
        st.error(f"Error generating report: {str(e)}")
        return None


def display_results(results):
    """Display analysis results in a nice format"""
    
    if not results:
        st.warning("No results to display.")
        return
    
    # Summary statistics
    total = len(results)
    eligible = sum(1 for r in results if r.get('eligible', False))
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Resumes", total)
    with col2:
        st.metric("✅ Eligible for Interview", eligible, delta=f"{eligible/total*100:.0f}%" if total > 0 else "0%")
    with col3:
        st.metric("❌ Not Eligible", total - eligible)
    
    # Display results in tabs
    tab1, tab2, tab3 = st.tabs(["📊 All Candidates", "✅ Eligible Candidates", "❌ Not Eligible Candidates"])
    
    with tab1:
        st.subheader("All Candidates")
        display_candidate_table(results, show_all=True)
    
    with tab2:
        st.subheader("Eligible Candidates 🎯")
        eligible_results = [r for r in results if r.get('eligible', False)]
        if eligible_results:
            display_candidate_table(eligible_results, show_all=False)
        else:
            st.info("No eligible candidates found.")
    
    with tab3:
        st.subheader("Not Eligible Candidates")
        not_eligible_results = [r for r in results if r.get('eligible', False) == False]
        if not_eligible_results:
            display_candidate_table(not_eligible_results, show_all=False)
        else:
            st.info("All candidates are eligible!")


def display_candidate_table(results, show_all=True):
    """Display candidates in a table format"""
    
    # Prepare data for DataFrame
    data = []
    for r in results:
        skills = r.get('skills', [])
        if isinstance(skills, list):
            skills = ', '.join(skills[:5])
        
        education = r.get('education', [])
        if isinstance(education, list):
            education = ', '.join(education)
        
        achievements = r.get('key_achievements', [])
        if isinstance(achievements, list):
            achievements = ', '.join(achievements[:2])
        
        data.append({
            'Name': r.get('name', 'Unknown'),
            'Email': r.get('email', 'Not found'),
            'Phone': r.get('phone', 'Not found'),
            'Designation': r.get('current_designation', 'Unknown'),
            'Company': r.get('company', 'Unknown'),
            'Experience': r.get('total_experience_years', '0'),
            'Skills': skills,
            'Education': education,
            'Achievements': achievements,
            'Score': r.get('score', 0),
            'Eligible': '✅ Yes' if r.get('eligible', False) else '❌ No'
        })
    
    df = pd.DataFrame(data)
    
    # Sort by score
    df = df.sort_values('Score', ascending=False)
    
    # Display with conditional formatting
    st.dataframe(
        df,
        column_config={
            "Score": st.column_config.NumberColumn(
                "Score (%)",
                help="Candidate's match score",
                format="%d %%",
                min_value=0,
                max_value=100,
            ),
            "Eligible": st.column_config.TextColumn(
                "Eligible",
                help="Eligible for interview",
            ),
        },
        hide_index=True,
        use_container_width=True
    )


def display_candidate_details(result):
    """Display detailed view of a single candidate"""
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"### 👤 {result.get('name', 'Unknown')}")
        st.markdown(f"**Email:** {result.get('email', 'Not found')}")
        st.markdown(f"**Phone:** {result.get('phone', 'Not found')}")
        st.markdown(f"**Current Designation:** {result.get('current_designation', 'Unknown')}")
        st.markdown(f"**Company:** {result.get('company', 'Unknown')}")
    
    with col2:
        score = result.get('score', 0)
        eligible = result.get('eligible', False)
        
        if eligible:
            st.markdown(f"""
            <div class="eligible-box">
                <h3 style="color:#28a745; margin:0;">✅ Eligible</h3>
                <p style="font-size:2rem; margin:0; color:#28a745;">{score}%</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="not-eligible-box">
                <h3 style="color:#dc3545; margin:0;">❌ Not Eligible</h3>
                <p style="font-size:2rem; margin:0; color:#dc3545;">{score}%</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Skills
    st.subheader("🛠️ Skills")
    skills = result.get('skills', [])
    if isinstance(skills, list):
        st.write(', '.join(skills) if skills else "No skills listed")
    else:
        st.write(skills)
    
    # Education
    st.subheader("🎓 Education")
    education = result.get('education', [])
    if isinstance(education, list):
        for edu in education:
            st.write(f"• {edu}")
    else:
        st.write(education)
    
    # Key Achievements
    st.subheader("🏆 Key Achievements")
    achievements = result.get('key_achievements', [])
    if isinstance(achievements, list):
        for achievement in achievements[:3]:
            st.write(f"• {achievement}")
    else:
        st.write(achievements)


def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<p class="main-header">📄 Resume Analyzer</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Powered by Ollama LLM - Upload resumes and get instant analysis</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Model selection
        model_options = ["llama3.2", "llama3.2:1b", "mistral", "llama3.1", "phi3"]
        selected_model = st.selectbox(
            "Select Ollama Model",
            options=model_options,
            index=0,
            help="Choose the Ollama model for analysis"
        )
        
        st.divider()
        
        # Job criteria
        st.subheader("🎯 Job Criteria")
        
        required_skills = st.text_input(
            "Required Skills",
            value="Python, Machine Learning, NLP, Data Analysis",
            help="Comma-separated list of required skills"
        )
        
        min_experience = st.number_input(
            "Minimum Experience (Years)",
            min_value=0,
            max_value=20,
            value=2,
            help="Minimum years of experience required"
        )
        
        st.divider()
        
        # About section
        st.subheader("ℹ️ About")
        st.info(
            """
            **Resume Analyzer** uses Ollama LLM to:
            - Extract candidate information
            - Score candidates based on criteria
            - Generate Excel reports
            - Shortlist eligible candidates
            """
        )
    
    # Main content area
    uploaded_files = st.file_uploader(
        "📤 Upload Resumes",
        type=['pdf', 'docx', 'txt'],
        accept_multiple_files=True,
        help="Upload one or more resumes in PDF, DOCX, or TXT format"
    )
    
    if uploaded_files:
        st.info(f"✅ {len(uploaded_files)} file(s) uploaded")
        
        # Process button
        if st.button("🚀 Analyze Resumes", type="primary", use_container_width=True):
            # Show progress
            progress_bar = st.progress(0, text="Starting analysis...")
            status_text = st.empty()
            
            # Process files
            with st.spinner("Analyzing resumes..."):
                results = process_uploaded_files(uploaded_files, selected_model, progress_bar)
            
            # Clear progress
            progress_bar.empty()
            
            if results:
                # Store results in session state
                st.session_state['results'] = results
                st.session_state['processed'] = True
                st.success(f"✅ Successfully analyzed {len(results)} resumes!")
                
                # Generate Excel report
                with st.spinner("Generating Excel report..."):
                    excel_path = generate_excel_report(results)
                    if excel_path and os.path.exists(excel_path):
                        st.session_state['excel_path'] = excel_path
                        
                        # Read the file for download
                        with open(excel_path, 'rb') as f:
                            excel_data = f.read()
                        st.session_state['excel_data'] = excel_data
                
                # Display results
                st.balloons()
                st.divider()
                display_results(results)
                
                # Download button for Excel report
                if 'excel_data' in st.session_state:
                    st.divider()
                    col1, col2, col3 = st.columns([1, 2, 1])
                    with col2:
                        st.download_button(
                            label="📥 Download Excel Report",
                            data=st.session_state['excel_data'],
                            file_name=f"resume_analysis_report_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
            
            else:
                st.error("❌ No results were generated. Please check your files.")
    
    else:
        # Show placeholder when no files uploaded
        st.markdown("""
        ### 📋 How to use:
        1. **Upload** resumes using the file uploader above
        2. **Configure** job criteria in the sidebar
        3. **Click** the "Analyze Resumes" button
        4. **View** results and download the Excel report
        
        ### 📄 Supported formats:
        - PDF (.pdf)
        - Word (.docx)
        - Text (.txt)
        """)
        
        # Show example preview
        st.divider()
        st.caption("💡 Tip: You can upload multiple resumes at once for batch processing")


# Run the app
if __name__ == "__main__":
    main()