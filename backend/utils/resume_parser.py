import os
import docx
import re
from PyPDF2 import PdfReader
from typing import Dict, List

class ResumeParser:
    def __init__(self):
        self.skill_keywords = [
            'python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'php', 'swift', 
            'kotlin', 'go', 'rust', 'sql', 'nosql', 'mongodb', 'postgresql', 
            'mysql', 'react', 'angular', 'vue', 'node.js', 'django', 'flask', 
            'spring', 'machine learning', 'deep learning', 'neural networks', 
            'computer vision', 'natural language processing', 'data analysis', 
            'data visualization', 'tableau', 'power bi', 'excel', 'aws', 
            'azure', 'google cloud', 'docker', 'kubernetes', 'git', 'jenkins', 
            'agile', 'scrum', 'project management', 'leadership', 'communication', 
            'problem solving', 'teamwork', 'data structures', 'algorithms'
        ]

    def parse_resume(self, file_path: str) -> Dict:
        try:
            text = self._extract_text(file_path)
            skills = self._extract_skills(text)
            education = self._extract_education(text)
            location = self._extract_location(text)
            
            return {
                'skills': skills,
                'education': education,
                'location': location,
                'resume_text': text[:1000]
            }
            
        except Exception as e:
            raise Exception(f"Error parsing resume: {str(e)}")

    def _extract_text(self, file_path: str) -> str:
        file_ext = file_path.split('.')[-1].lower()
        
        if file_ext == 'pdf':
            return self._extract_from_pdf(file_path)
        elif file_ext in ['doc', 'docx']:
            return self._extract_from_doc(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")

    def _extract_from_pdf(self, file_path: str) -> str:
        text = ""
        try:
            with open(file_path, 'rb') as file:
                reader = PdfReader(file)
                for page in reader.pages:
                    text += page.extract_text() or ""
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
        return text

    def _extract_from_doc(self, file_path: str) -> str:
        try:
            doc = docx.Document(file_path)
            return "\n".join([paragraph.text for paragraph in doc.paragraphs])
        except Exception as e:
            raise Exception(f"Error reading Word document: {str(e)}")

    def _extract_skills(self, text: str) -> List[str]:
        text_lower = text.lower()
        found_skills = []
        
        for skill in self.skill_keywords:
            if skill in text_lower:
                found_skills.append(skill.title())
        
        return list(set(found_skills))

    def _extract_education(self, text: str) -> Dict:
        education = {
            'institution': '',
            'degree': '',
            'field': '',
            'cgpa': '',
            'graduation_year': ''
        }
        
        lines = text.split('\n')
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            if any(word in line_lower for word in ['bachelor', 'b.tech', 'b.e', 'b.sc']):
                education['degree'] = 'Bachelor\'s'
            elif any(word in line_lower for word in ['master', 'm.tech', 'm.sc', 'mba']):
                education['degree'] = 'Master\'s'
            elif 'phd' in line_lower or 'doctor' in line_lower:
                education['degree'] = 'PhD'
            
            cgpa_match = re.search(r'(cgpa|gpa)[:\s]*([0-9]\.[0-9]+|[0-9]+)', line_lower)
            if cgpa_match:
                education['cgpa'] = cgpa_match.group(2)
            
            year_match = re.search(r'(20[0-9]{2})', line)
            if year_match:
                education['graduation_year'] = year_match.group(1)
        
        return education

    def _extract_location(self, text: str) -> str:
        indian_cities = [
            'bangalore', 'bengaluru', 'mumbai', 'delhi', 'hyderabad', 'chennai',
            'kolkata', 'pune', 'ahmedabad', 'jaipur', 'lucknow', 'kanpur',
            'nagpur', 'indore', 'thane', 'bhopal', 'visakhapatnam', 'patna'
        ]
        
        text_lower = text.lower()
        for city in indian_cities:
            if city in text_lower:
                return city.title()
        
        return 'India'