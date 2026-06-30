"""
Excel Report Generator - Creates structured Excel report from resume analysis
"""

import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from datetime import datetime
import config


class ExcelReportGenerator:
    """Generate Excel reports from resume analysis data"""
    
    def __init__(self, output_path=None):
        self.output_path = output_path or f"{config.OUTPUT_FOLDER}{config.OUTPUT_EXCEL}"
    
    def generate_report(self, results):
        """Generate Excel report from analysis results"""
        try:
            # Create workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Resume Analysis Report"
            
            # Add title
            ws.merge_cells('A1:K1')
            title_cell = ws['A1']
            title_cell.value = f"Resume Analysis Report - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            title_cell.font = Font(size=16, bold=True)
            title_cell.alignment = Alignment(horizontal='center')
            
            # Add summary
            ws.merge_cells('A2:K2')
            summary_cell = ws['A2']
            total = len(results)
            eligible = sum(1 for r in results if r.get('eligible', False))
            summary_cell.value = f"Total Candidates: {total} | Eligible for Interview: {eligible} | Screening Date: {datetime.now().strftime('%Y-%m-%d')}"
            summary_cell.font = Font(size=11)
            summary_cell.alignment = Alignment(horizontal='center')
            
            # Headers (row 4)
            headers = ['#', 'Candidate Name', 'Email', 'Phone', 'Current Designation', 
                       'Current Company', 'Experience (Years)', 'Skills', 'Education', 
                       'Key Achievements', 'Score (%)', 'Eligible']
            
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=4, column=col, value=header)
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                cell.alignment = Alignment(horizontal='center', vertical='center')
            
            # Add data (starting from row 5)
            # Sort results by score (highest first)
            sorted_results = sorted(results, key=lambda x: x.get('score', 0), reverse=True)
            
            for row_idx, result in enumerate(sorted_results, 5):
                # Handle skills as string
                skills = result.get('skills', [])
                if isinstance(skills, list):
                    skills = ', '.join(skills[:5])  # Top 5 skills only
                elif not skills:
                    skills = 'Not specified'
                
                # Handle education as string
                education = result.get('education', [])
                if isinstance(education, list):
                    education = ', '.join(education)
                elif not education:
                    education = 'Not specified'
                
                # Handle achievements as string
                achievements = result.get('key_achievements', [])
                if isinstance(achievements, list):
                    achievements = ', '.join(achievements[:3])  # Top 3 achievements
                elif not achievements:
                    achievements = 'Not specified'
                
                # Row data
                row_data = [
                    row_idx - 4,  # Serial number
                    result.get('name', 'Unknown'),
                    result.get('email', 'Not found'),
                    result.get('phone', 'Not found'),
                    result.get('current_designation', 'Unknown'),
                    result.get('company', 'Unknown'),
                    result.get('total_experience_years', '0'),
                    skills,
                    education,
                    achievements,
                    result.get('score', 0),
                    'Yes' if result.get('eligible', False) else 'No'
                ]
                
                # Write data
                for col, value in enumerate(row_data, 1):
                    cell = ws.cell(row=row_idx, column=col, value=value)
                    cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                    
                    # Color coding for eligibility
                    if col == 12:  # Eligible column
                        if value == 'Yes':
                            cell.fill = PatternFill(start_color="92D050", end_color="92D050", fill_type="solid")
                            cell.font = Font(bold=True, color="006100")
                        else:
                            cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
                            cell.font = Font(bold=True, color="9C0006")
            
            # Auto-adjust column widths
            for col in range(1, len(headers) + 1):
                max_length = 0
                # Get column letter
                col_letter = chr(64 + col) if col <= 26 else 'A' + chr(64 + col - 26)
                for row in range(1, ws.max_row + 1):
                    cell_value = ws.cell(row=row, column=col).value
                    if cell_value:
                        length = len(str(cell_value))
                        if length > max_length:
                            max_length = length
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[col_letter].width = adjusted_width
            
            # Create output directory if it doesn't exist
            output_dir = os.path.dirname(self.output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            # Save the file
            wb.save(self.output_path)
            print(f"✅ Excel report saved to: {self.output_path}")
            
            return self.output_path
            
        except PermissionError:
            print(f"❌ Permission denied! Please close the Excel file if it's open.")
            print(f"   File: {self.output_path}")
            # Try saving with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            fallback_path = f"{config.OUTPUT_FOLDER}resume_analysis_report_{timestamp}.xlsx"
            print(f"   Saving with different name: {fallback_path}")
            
            output_dir = os.path.dirname(fallback_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            wb.save(fallback_path)
            print(f"✅ Excel report saved to: {fallback_path}")
            return fallback_path
            
        except Exception as e:
            print(f"❌ Error generating report: {str(e)}")
            raise