"""
Main Application - Resume Analyzer
Processes multiple resumes and generates Excel report
"""

import os
import sys
import config
from resume_analyzer import ResumeParser, ResumeAnalyzer
from excel_generator import ExcelReportGenerator


class ResumeAnalyzerApp:
    """Main application class"""
    
    def __init__(self):
        self.analyzer = ResumeAnalyzer()
        self.results = []
    
    def process_resumes(self, folder_path=None):
        """Process all resumes in the folder"""
        folder_path = folder_path or config.RESUME_FOLDER
        
        # Check if folder exists
        if not os.path.exists(folder_path):
            print(f"❌ Error: Folder '{folder_path}' not found!")
            return False
        
        # Get all resume files
        supported_formats = ('.pdf', '.docx', '.txt')
        resume_files = [f for f in os.listdir(folder_path) 
                       if f.lower().endswith(supported_formats)]
        
        if not resume_files:
            print(f"❌ No resume files found in '{folder_path}'")
            print(f"   Supported formats: {', '.join(supported_formats)}")
            return False
        
        print(f"\n{'='*60}")
        print(f"  RESUME ANALYZER - Processing {len(resume_files)} Resumes")
        print(f"{'='*60}\n")
        
        for i, filename in enumerate(resume_files, 1):
            file_path = os.path.join(folder_path, filename)
            print(f"[{i}/{len(resume_files)}] Processing: {filename}")
            
            try:
                # Extract text
                parser = ResumeParser(file_path)
                text = parser.extract_text()
                cleaned_text = ResumeParser.clean_text(text)
                
                if not cleaned_text:
                    print(f"  ⚠️  No text extracted from {filename}")
                    continue
                
                # Analyze with LLM
                print(f"  🔍 Analyzing with {config.OLLAMA_MODEL}...")
                result = self.analyzer.analyze_resume(cleaned_text)
                
                # Store result
                result['filename'] = filename
                self.results.append(result)
                
                # Print summary
                score = result.get('score', 0)
                eligible = result.get('eligible', False)
                status = "✅ ELIGIBLE" if eligible else "❌ Not Eligible"
                print(f"  📊 Score: {score}% - {status}")
                print(f"  👤 Name: {result.get('name', 'Unknown')}")
                print(f"  📧 Email: {result.get('email', 'Not found')}")
                print(f"  💼 Experience: {result.get('total_experience_years', '0')} years")
                skills = result.get('skills', [])
                if isinstance(skills, list):
                    skills = skills[:5]
                print(f"  🛠️  Skills: {', '.join(skills)}")
                print("-" * 40)
                
            except Exception as e:
                print(f"  ❌ Error processing {filename}: {str(e)}")
                continue
        
        return True
    
    def generate_report(self):
        """Generate Excel report"""
        if not self.results:
            print("\n⚠️  No results to generate report!")
            return None
        
        print(f"\n📊 Generating Excel report...")
        
        try:
            # Create output folder if it doesn't exist
            output_folder = config.OUTPUT_FOLDER
            if output_folder and not os.path.exists(output_folder):
                os.makedirs(output_folder)
                print(f"📁 Created output folder: {output_folder}")
            
            # Generate the report
            generator = ExcelReportGenerator()
            output_path = generator.generate_report(self.results)
            
            if output_path and os.path.exists(output_path):
                print(f"✅ Report generated successfully!")
                print(f"📁 Report saved at: {output_path}")
                return output_path
            else:
                print(f"❌ Report generation failed!")
                return None
                
        except PermissionError:
            print(f"❌ Permission denied! Please close any Excel file that might be open.")
            # Try with a different filename
            try:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                fallback_path = f"{config.OUTPUT_FOLDER}resume_analysis_{timestamp}.xlsx"
                print(f"📁 Trying to save as: {fallback_path}")
                
                output_folder = os.path.dirname(fallback_path)
                if output_folder and not os.path.exists(output_folder):
                    os.makedirs(output_folder)
                
                generator = ExcelReportGenerator(fallback_path)
                output_path = generator.generate_report(self.results)
                print(f"✅ Report saved as: {fallback_path}")
                return output_path
            except Exception as e2:
                print(f"❌ Failed to save report: {e2}")
                return None
                
        except Exception as e:
            print(f"❌ Failed to generate report: {str(e)}")
            return None
    
    def print_summary(self):
        """Print summary of results"""
        if not self.results:
            return
        
        total = len(self.results)
        eligible = sum(1 for r in self.results if r.get('eligible', False))
        
        print(f"\n{'='*60}")
        print(f"  SUMMARY REPORT")
        print(f"{'='*60}")
        print(f"  Total Resumes Processed: {total}")
        print(f"  ✅ Eligible for Interview: {eligible}")
        print(f"  ❌ Not Eligible: {total - eligible}")
        
        if eligible > 0:
            print(f"\n  🎯 Shortlisted Candidates:")
            for idx, r in enumerate(sorted(self.results, key=lambda x: x.get('score', 0), reverse=True), 1):
                if r.get('eligible', False):
                    print(f"    {idx}. {r.get('name', 'Unknown')} - Score: {r.get('score', 0)}%")
        print(f"{'='*60}\n")


def main():
    """Main entry point"""
    print("\n" + "="*60)
    print("  🚀 RESUME ANALYZER v1.0")
    print("  Powered by Ollama LLM")
    print("="*60)
    
    # Create app
    app = ResumeAnalyzerApp()
    
    # Process resumes
    if app.process_resumes():
        # Print summary
        app.print_summary()
        
        # Generate report
        output_path = app.generate_report()
        
        if output_path:
            print(f"\n✅ Process completed successfully!")
            print(f"📁 Report saved at: {output_path}")
        else:
            print(f"\n⚠️  Process completed but report generation failed.")
    else:
        print("\n❌ Processing failed. Please check your setup.")
        print("📁 Make sure:")
        print("   1. The 'resumes/' folder exists")
        print("   2. You have .txt, .pdf, or .docx files in the folder")
        print("   3. Ollama is running with the model: " + config.OLLAMA_MODEL)
        print("\n   To check Ollama, run: ollama list")
    
    print("\nPress Enter to exit...")
    input()


if __name__ == "__main__":
    main()