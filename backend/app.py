from flask import Flask, request, jsonify
from flask_cors import CORS
from config import Config
from models import db, Candidate, Internship
from utils.resume_parser import ResumeParser
from utils.recommender import RecommendationEngine
from utils.translator import TranslationService
import os
import json
from datetime import datetime

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    CORS(app)
    
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs('database', exist_ok=True)
    
    return app

app = create_app()
resume_parser = ResumeParser()
recommendation_engine = RecommendationEngine()
translation_service = TranslationService()

@app.route('/')
def home():
    return jsonify({
        "message": "PM Internship Scheme API", 
        "version": "1.0"
    })

@app.route('/api/upload-resume', methods=['POST'])
def upload_resume():
    try:
        if 'resume' not in request.files:
            return jsonify({"error": "No file uploaded"}), 400
        
        file = request.files['resume']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        allowed_extensions = app.config['ALLOWED_EXTENSIONS']
        if not ('.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
            return jsonify({"error": "Invalid file type. Allowed: PDF, DOC, DOCX"}), 400
        
        filename = f"resume_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        parsed_data = resume_parser.parse_resume(filepath)
        os.remove(filepath)
        
        return jsonify({
            "success": True,
            "message": "Resume parsed successfully",
            "data": parsed_data
        })
        
    except Exception as e:
        return jsonify({"error": f"Error processing resume: {str(e)}"}), 500

@app.route('/api/profile', methods=['POST'])
def save_profile():
    try:
        data = request.get_json()
        
        required_fields = ['email', 'name', 'education', 'skills', 'location']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        existing_candidate = Candidate.query.filter_by(email=data['email']).first()
        
        if existing_candidate:
            existing_candidate.name = data['name']
            existing_candidate.education = json.dumps(data['education'])
            existing_candidate.skills = json.dumps(data['skills'])
            existing_candidate.location = data['location']
            existing_candidate.cgpa = data.get('cgpa')
        else:
            candidate = Candidate(
                email=data['email'],
                name=data['name'],
                education=json.dumps(data['education']),
                skills=json.dumps(data['skills']),
                location=data['location'],
                cgpa=data.get('cgpa')
            )
            db.session.add(candidate)
        
        db.session.commit()
        
        return jsonify({
            "success": True,
            "message": "Profile saved successfully"
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Error saving profile: {str(e)}"}), 500

@app.route('/api/recommend', methods=['POST'])
def get_recommendations():
    try:
        data = request.get_json()
        
        candidate_data = None
        if 'email' in data:
            candidate = Candidate.query.filter_by(email=data['email']).first()
            if candidate:
                candidate_data = candidate.to_dict()
        
        if not candidate_data:
            candidate_data = {
                'skills': data.get('skills', []),
                'education': data.get('education', {}),
                'location': data.get('location', ''),
                'interests': data.get('interests', [])
            }
        
        recommendations = recommendation_engine.get_recommendations(candidate_data)
        
        return jsonify({
            "success": True,
            "count": len(recommendations),
            "recommendations": recommendations
        })
        
    except Exception as e:
        return jsonify({"error": f"Error getting recommendations: {str(e)}"}), 500

@app.route('/api/translate', methods=['POST'])
def translate_text():
    try:
        data = request.get_json()
        text = data.get('text', '')
        target_language = data.get('target_language', 'en')
        
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        translated_text = translation_service.translate(text, target_language)
        
        return jsonify({
            "success": True,
            "original_text": text,
            "translated_text": translated_text,
            "target_language": target_language
        })
        
    except Exception as e:
        return jsonify({"error": f"Translation error: {str(e)}"}), 500

@app.route('/api/internships', methods=['GET'])
def get_internships():
    try:
        internships = Internship.query.filter_by(is_active=True).all()
        
        if not internships:
            internships = recommendation_engine._get_sample_recommendations()
            return jsonify({
                "success": True,
                "count": len(internships),
                "internships": internships
            })
        
        return jsonify({
            "success": True,
            "count": len(internships),
            "internships": [internship.to_dict() for internship in internships]
        })
        
    except Exception as e:
        return jsonify({"error": f"Error fetching internships: {str(e)}"}), 500

@app.before_first_request
def initialize_database():
    with app.app_context():
        db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5000)