import json
from models import Internship

class RecommendationEngine:
    def __init__(self):
        pass

    def get_recommendations(self, candidate_data: dict, top_n: int = 5) -> list:
        try:
            internships = Internship.query.filter_by(is_active=True).all()
            
            if not internships:
                return self._get_sample_recommendations()
            
            candidate_skills = [skill.lower() for skill in candidate_data.get('skills', [])]
            candidate_location = candidate_data.get('location', '').lower()
            candidate_education = candidate_data.get('education', {}).get('degree', '').lower()
            
            scored_internships = []
            
            for internship in internships:
                internship_dict = internship.to_dict()
                score = self._calculate_match_score(
                    internship_dict, 
                    candidate_skills, 
                    candidate_location, 
                    candidate_education
                )
                
                if score > 20:
                    scored_internships.append({
                        **internship_dict,
                        'match_score': score
                    })
            
            scored_internships.sort(key=lambda x: x['match_score'], reverse=True)
            return scored_internships[:top_n]
            
        except Exception as e:
            print(f"Error in recommendation engine: {str(e)}")
            return self._get_sample_recommendations()

    def _calculate_match_score(self, internship: dict, candidate_skills: list, candidate_location: str, candidate_education: str) -> float:
        score = 0
        
        required_skills = [skill.lower() for skill in internship.get('required_skills', [])]
        preferred_skills = [skill.lower() for skill in internship.get('preferred_skills', [])]
        
        matched_required = sum(1 for skill in required_skills if skill in candidate_skills)
        if required_skills:
            score += (matched_required / len(required_skills)) * 60
        
        matched_preferred = sum(1 for skill in preferred_skills if skill in candidate_skills)
        if preferred_skills:
            score += (matched_preferred / len(preferred_skills)) * 20
        
        internship_location = internship.get('location', '').lower()
        if candidate_location and internship_location:
            if candidate_location in internship_location or internship_location in candidate_location:
                score += 10
        
        education_requirements = [edu.lower() for edu in internship.get('education_requirements', [])]
        if candidate_education and education_requirements:
            if any(req in candidate_education for req in education_requirements):
                score += 10
        
        return min(100, round(score, 1))

    def _get_sample_recommendations(self):
        return [
            {
                'id': 1,
                'title': 'AI & Machine Learning Intern',
                'company': 'Microsoft',
                'description': 'Work on cutting-edge AI projects with Microsoft\'s research team. Opportunity to contribute to real-world AI solutions deployed on Azure cloud platform.',
                'required_skills': ['Python', 'Machine Learning', 'TensorFlow', 'Azure'],
                'preferred_skills': ['PyTorch', 'Deep Learning', 'Computer Vision'],
                'location': 'Bangalore, India',
                'duration': '6 months',
                'stipend': '₹35,000/month',
                'category': 'AI/ML',
                'min_cgpa': 3.5,
                'education_requirements': ['Bachelor\'s', 'Master\'s'],
                'match_score': 98
            },
            {
                'id': 2,
                'title': 'Software Engineering Intern',
                'company': 'Google',
                'description': 'Join Google\'s software engineering team to work on scalable systems and innovative products.',
                'required_skills': ['Java', 'C++', 'Algorithms', 'Data Structures'],
                'preferred_skills': ['Python', 'JavaScript', 'System Design'],
                'location': 'Hyderabad, India',
                'duration': '3 months',
                'stipend': '₹30,000/month',
                'category': 'Software Development',
                'min_cgpa': 3.7,
                'education_requirements': ['Bachelor\'s', 'Master\'s'],
                'match_score': 92
            },
            {
                'id': 3,
                'title': 'Data Science Intern',
                'company': 'Amazon',
                'description': 'Work with Amazon\'s data science team on analytics and machine learning projects.',
                'required_skills': ['Python', 'SQL', 'AWS', 'Data Analysis'],
                'preferred_skills': ['R', 'Tableau', 'Machine Learning'],
                'location': 'Bangalore, India',
                'duration': '6 months',
                'stipend': '₹32,000/month',
                'category': 'Data Science',
                'min_cgpa': 3.3,
                'education_requirements': ['Bachelor\'s', 'Master\'s'],
                'match_score': 89
            }
        ]