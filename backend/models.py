from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Candidate(db.Model):
    __tablename__ = 'candidates'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    education = db.Column(db.Text, nullable=False)
    skills = db.Column(db.Text, nullable=False)
    cgpa = db.Column(db.Float, nullable=True)
    location = db.Column(db.String(100), nullable=False)
    interests = db.Column(db.Text, nullable=True)
    resume_text = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'education': json.loads(self.education),
            'skills': json.loads(self.skills),
            'cgpa': self.cgpa,
            'location': self.location,
            'interests': json.loads(self.interests) if self.interests else [],
            'resume_text': self.resume_text,
            'created_at': self.created_at.isoformat()
        }

class Internship(db.Model):
    __tablename__ = 'internships'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    required_skills = db.Column(db.Text, nullable=False)
    preferred_skills = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(100), nullable=False)
    duration = db.Column(db.String(50), nullable=True)
    stipend = db.Column(db.String(100), nullable=True)
    category = db.Column(db.String(100), nullable=False)
    min_cgpa = db.Column(db.Float, nullable=True)
    education_requirements = db.Column(db.Text, nullable=True)
    application_deadline = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'company': self.company,
            'description': self.description,
            'required_skills': json.loads(self.required_skills),
            'preferred_skills': json.loads(self.preferred_skills) if self.preferred_skills else [],
            'location': self.location,
            'duration': self.duration,
            'stipend': self.stipend,
            'category': self.category,
            'min_cgpa': self.min_cgpa,
            'education_requirements': json.loads(self.education_requirements) if self.education_requirements else [],
            'application_deadline': self.application_deadline.isoformat() if self.application_deadline else None,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }