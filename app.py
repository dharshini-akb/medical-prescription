#!/usr/bin/env python3
"""
Flask Web Application for Medical Prescription Analyzer
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_cors import CORS
import os
import json
from datetime import datetime
from medical_prescription_analyzer import MedicalPrescriptionAnalyzer, DrugDatabase
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
CORS(app)

# Initialize the analyzer
analyzer = MedicalPrescriptionAnalyzer()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_prescription():
    """Analyze a prescription"""
    try:
        data = request.get_json()
        
        if not data or 'prescription_text' not in data:
            return jsonify({'error': 'No prescription text provided'}), 400
        
        prescription_text = data['prescription_text']
        
        if not prescription_text.strip():
            return jsonify({'error': 'Prescription text cannot be empty'}), 400
        
        # Analyze the prescription
        results = analyzer.analyze_prescription(prescription_text)
        
        return jsonify(results)
        
    except Exception as e:
        logger.error(f"Error analyzing prescription: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/drugs', methods=['GET'])
def get_drugs():
    """Get all drugs in the database"""
    try:
        drugs = analyzer.get_drug_database()
        return jsonify(drugs)
    except Exception as e:
        logger.error(f"Error getting drugs: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/drugs', methods=['POST'])
def add_drug():
    """Add a new drug to the database"""
    try:
        data = request.get_json()
        
        if not data or 'name' not in data or 'info' not in data:
            return jsonify({'error': 'Drug name and info are required'}), 400
        
        drug_name = data['name']
        drug_info = data['info']
        
        analyzer.add_drug_to_database(drug_name, drug_info)
        
        return jsonify({'message': f'Drug {drug_name} added successfully'})
        
    except Exception as e:
        logger.error(f"Error adding drug: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)
