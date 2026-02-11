#!/usr/bin/env python3
"""
Medical Prescription Analyzer
A comprehensive system for analyzing and validating medical prescriptions using IBM Watsonx.ai
"""

import os
import json
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import re

# Import new modules
from image_processor import PrescriptionImageProcessor
from allergy_checker import AllergyChecker
from dosage_calculator import DosageCalculator, PatientInfo
from medication_scheduler import MedicationScheduler
from patient_manager import PatientManager, PatientProfile, Gender, BloodType
from huggingface_ner import HuggingFaceNER, is_available as hf_available

# IBM Watsonx.ai imports (optional)
try:
    from ibm_watsonx_ai import APIClient, Credentials
    from ibm_watsonx_ai.foundation_models import ModelInference
    from ibm_watsonx_ai.foundation_models.utils import Toolkit
    WATSONX_AVAILABLE = True
except ImportError:
    WATSONX_AVAILABLE = False
    logger.warning("IBM Watsonx.ai not available. Install with: pip install ibm-watsonx-ai")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class Medication:
    """Represents a medication with its properties"""
    name: str
    dosage: str
    frequency: str
    duration: str
    instructions: str
    generic_name: Optional[str] = None
    drug_class: Optional[str] = None
    contraindications: Optional[List[str]] = None
    side_effects: Optional[List[str]] = None

@dataclass
class Prescription:
    """Represents a complete prescription"""
    patient_name: str
    doctor_name: str
    date: str
    medications: List[Medication]
    additional_notes: Optional[str] = None

@dataclass
class ValidationResult:
    """Result of prescription validation"""
    is_valid: bool
    warnings: List[str]
    errors: List[str]
    suggestions: List[str]
    drug_interactions: List[str]

class DrugDatabase:
    """Manages the drug database for validation"""
    
    def __init__(self, database_file: str = "drug_database.json"):
        self.database_file = database_file
        self.drugs = self._load_database()
    
    def _load_database(self) -> Dict:
        """Load drug database from JSON file"""
        try:
            if os.path.exists(self.database_file):
                with open(self.database_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                logger.warning(f"Database file {self.database_file} not found. Creating empty database.")
                return {}
        except Exception as e:
            logger.error(f"Error loading database: {e}")
            return {}
    
    def save_database(self):
        """Save drug database to JSON file"""
        try:
            with open(self.database_file, 'w', encoding='utf-8') as f:
                json.dump(self.drugs, f, indent=2, ensure_ascii=False)
            logger.info("Database saved successfully")
        except Exception as e:
            logger.error(f"Error saving database: {e}")
    
    def add_drug(self, drug_name: str, drug_info: Dict):
        """Add a new drug to the database"""
        self.drugs[drug_name.lower()] = drug_info
        self.save_database()
    
    def search_drug(self, drug_name: str) -> Optional[Dict]:
        """Search for a drug in the database"""
        return self.drugs.get(drug_name.lower())
    
    def get_all_drugs(self) -> Dict:
        """Get all drugs in the database"""
        return self.drugs

class PrescriptionParser:
    """Parses prescription text to extract structured information"""
    
    def __init__(self):
        self.medication_patterns = {
            'dosage': r'(\d+(?:\.\d+)?)\s*(mg|g|ml|mcg|units?|tablets?|capsules?|drops?)',
            'frequency': r'(once|twice|thrice|daily|weekly|monthly|as needed|every\s+\d+\s+hours?)',
            'duration': r'(for\s+\d+\s+(?:days?|weeks?|months?)|until\s+finished)',
            'instructions': r'(take|with|before|after|at|with\s+food|on\s+empty\s+stomach)'
        }
    
    def parse_prescription(self, prescription_text: str) -> Prescription:
        """Parse prescription text and return structured Prescription object"""
        try:
            # Extract basic information
            patient_name = self._extract_patient_name(prescription_text)
            doctor_name = self._extract_doctor_name(prescription_text)
            date = self._extract_date(prescription_text)
            
            # Extract medications
            medications = self._extract_medications(prescription_text)
            
            return Prescription(
                patient_name=patient_name,
                doctor_name=doctor_name,
                date=date,
                medications=medications
            )
        except Exception as e:
            logger.error(f"Error parsing prescription: {e}")
            raise
    
    def _extract_patient_name(self, text: str) -> str:
        """Extract patient name from prescription text"""
        # Look for common patterns
        patterns = [
            r'Patient:\s*([A-Za-z\s]+)',
            r'Name:\s*([A-Za-z\s]+)',
            r'Rx for:\s*([A-Za-z\s]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Unknown Patient"
    
    def _extract_doctor_name(self, text: str) -> str:
        """Extract doctor name from prescription text"""
        patterns = [
            r'Dr\.\s*([A-Za-z\s]+)',
            r'Doctor:\s*([A-Za-z\s]+)',
            r'Prescribed by:\s*([A-Za-z\s]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Unknown Doctor"
    
    def _extract_date(self, text: str) -> str:
        """Extract prescription date from text"""
        patterns = [
            r'Date:\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return datetime.now().strftime("%m/%d/%Y")
    
    def _extract_medications(self, text: str) -> List[Medication]:
        """Extract medication information from prescription text"""
        medications = []
        
        # Split text into lines and look for medication patterns
        lines = text.split('\n')
        current_medication = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Strip leading list numbering or bullets like "1.", "2)", "-"
            line = re.sub(r'^(?:[-*]|\d+[.)])\s*', '', line)
            
            # Check if line contains a medication name (basic heuristic)
            if self._is_medication_line(line):
                if current_medication:
                    medications.append(current_medication)
                
                current_medication = self._parse_medication_line(line)
            elif current_medication and self._is_dosage_line(line):
                # Add dosage information to current medication
                dosage_info = self._extract_dosage_info(line)
                if dosage_info:
                    current_medication.dosage = dosage_info.get('dosage', current_medication.dosage)
                    current_medication.frequency = dosage_info.get('frequency', current_medication.frequency)
                    current_medication.duration = dosage_info.get('duration', current_medication.duration)
                    current_medication.instructions = dosage_info.get('instructions', current_medication.instructions)
        
        if current_medication:
            medications.append(current_medication)
        
        return medications
    
    def _is_medication_line(self, line: str) -> bool:
        """Check if a line contains medication information"""
        # Look for common medication indicators
        medication_indicators = ['mg', 'tablet', 'capsule', 'ml', 'drops', 'cream', 'ointment']
        return any(indicator in line.lower() for indicator in medication_indicators)
    
    def _is_dosage_line(self, line: str) -> bool:
        """Check if a line contains dosage information"""
        dosage_indicators = ['take', 'twice', 'daily', 'with', 'before', 'after']
        return any(indicator in line.lower() for indicator in dosage_indicators)
    
    def _parse_medication_line(self, line: str) -> Medication:
        """Parse a single medication line"""
        # Sanitize any leading numbering/bullets
        line = re.sub(r'^(?:[-*]|\d+[.)])\s*', '', line)
        
        # Extract medication name (everything before first number or dosage unit)
        name_match = re.match(r'^([A-Za-z][A-Za-z\s\-]+?)(?=\s*\d|\s*(?:mg|g|ml|mcg|units?|tablets?|capsules?|drops?)\b|$)', line, re.IGNORECASE)
        if name_match:
            medication_name = name_match.group(1).strip()
        else:
            # Fallback: first alphabetic token
            tokens = [t for t in re.split(r'\s+', line) if re.search(r'[A-Za-z]', t)]
            medication_name = tokens[0] if tokens else line
        
        # Extract dosage information
        dosage_info = self._extract_dosage_info(line)
        
        return Medication(
            name=medication_name,
            dosage=dosage_info.get('dosage', ''),
            frequency=dosage_info.get('frequency', ''),
            duration=dosage_info.get('duration', ''),
            instructions=dosage_info.get('instructions', '')
        )
    
    def _extract_dosage_info(self, line: str) -> Dict[str, str]:
        """Extract dosage information from a line"""
        info = {}
        
        # Extract dosage
        dosage_match = re.search(self.medication_patterns['dosage'], line, re.IGNORECASE)
        if dosage_match:
            info['dosage'] = dosage_match.group(0)
        
        # Extract frequency
        frequency_match = re.search(self.medication_patterns['frequency'], line, re.IGNORECASE)
        if frequency_match:
            info['frequency'] = frequency_match.group(0)
        
        # Extract duration
        duration_match = re.search(self.medication_patterns['duration'], line, re.IGNORECASE)
        if duration_match:
            info['duration'] = duration_match.group(0)
        
        # Extract instructions
        instruction_match = re.search(self.medication_patterns['instructions'], line, re.IGNORECASE)
        if instruction_match:
            info['instructions'] = instruction_match.group(0)
        
        return info

class PrescriptionValidator:
    """Validates prescriptions against drug database and checks for issues"""
    
    def __init__(self, drug_database: DrugDatabase):
        self.drug_database = drug_database
    
    def validate_prescription(self, prescription: Prescription, patient_age: int = None) -> ValidationResult:
        """Validate a prescription and return validation results"""
        warnings = []
        errors = []
        suggestions = []
        drug_interactions = []
        
        # Validate each medication
        for medication in prescription.medications:
            med_validation = self._validate_medication(medication, patient_age)
            warnings.extend(med_validation['warnings'])
            errors.extend(med_validation['errors'])
            suggestions.extend(med_validation['suggestions'])
        
        # Check for drug interactions
        drug_interactions = self._check_drug_interactions(prescription.medications)
        
        # Check for dosage issues
        dosage_issues = self._check_dosage_issues(prescription.medications)
        warnings.extend(dosage_issues)
        
        # Age-specific recommendations
        if patient_age is not None:
            age_recommendations = self._get_age_specific_recommendations(prescription.medications, patient_age)
            suggestions.extend(age_recommendations)
        
        is_valid = len(errors) == 0
        
        return ValidationResult(
            is_valid=is_valid,
            warnings=warnings,
            errors=errors,
            suggestions=suggestions,
            drug_interactions=drug_interactions
        )
    
    def _validate_medication(self, medication: Medication, patient_age: int = None) -> Dict[str, List[str]]:
        """Validate a single medication"""
        warnings = []
        errors = []
        suggestions = []
        
        # Check if medication exists in database
        drug_info = self.drug_database.search_drug(medication.name)
        
        if not drug_info:
            warnings.append(f"Medication '{medication.name}' not found in database")
            suggestions.append(f"Consider verifying the spelling of '{medication.name}'")
        else:
            # Validate dosage
            if drug_info.get('max_dosage') and medication.dosage:
                # Basic dosage validation (simplified)
                try:
                    prescribed_dosage = float(re.findall(r'\d+\.?\d*', medication.dosage)[0])
                    max_dosage = float(drug_info['max_dosage'])
                    if prescribed_dosage > max_dosage:
                        errors.append(f"Dosage {medication.dosage} exceeds maximum recommended dosage for {medication.name}")
                except (ValueError, IndexError):
                    warnings.append(f"Could not validate dosage for {medication.name}")
            
            # Age-specific dosage validation
            if patient_age is not None and drug_info.get('age_restrictions'):
                age_warnings = self._check_age_restrictions(medication, drug_info, patient_age)
                warnings.extend(age_warnings)
        
        return {
            'warnings': warnings,
            'errors': errors,
            'suggestions': suggestions
        }
    
    def _check_drug_interactions(self, medications: List[Medication]) -> List[str]:
        """Check for potential drug interactions"""
        interactions = []
        
        # Simple interaction check (in a real system, this would be more sophisticated)
        medication_names = [med.name.lower() for med in medications]
        
        # Known interaction pairs (simplified)
        interaction_pairs = [
            ('warfarin', 'aspirin'),
            ('warfarin', 'ibuprofen'),
            ('digoxin', 'furosemide'),
            ('metformin', 'alcohol')
        ]
        
        for med1, med2 in interaction_pairs:
            if med1 in medication_names and med2 in medication_names:
                interactions.append(f"Potential interaction between {med1} and {med2}")
        
        return interactions
    
    def _check_dosage_issues(self, medications: List[Medication]) -> List[str]:
        """Check for dosage-related issues"""
        issues = []
        
        for medication in medications:
            if not medication.dosage:
                issues.append(f"No dosage specified for {medication.name}")
            
            if not medication.frequency:
                issues.append(f"No frequency specified for {medication.name}")
        
        return issues
    
    def _check_age_restrictions(self, medication: Medication, drug_info: Dict, patient_age: int) -> List[str]:
        """Check age-specific restrictions for medications"""
        warnings = []
        
        age_restrictions = drug_info.get('age_restrictions', {})
        
        # Check minimum age
        if 'min_age' in age_restrictions and patient_age < age_restrictions['min_age']:
            warnings.append(f"{medication.name} not recommended for patients under {age_restrictions['min_age']} years old")
        
        # Check maximum age
        if 'max_age' in age_restrictions and patient_age > age_restrictions['max_age']:
            warnings.append(f"{medication.name} not recommended for patients over {age_restrictions['max_age']} years old")
        
        # Check age-specific dosage adjustments
        if 'age_dosage_adjustments' in age_restrictions:
            adjustments = age_restrictions['age_dosage_adjustments']
            for age_range, adjustment in adjustments.items():
                if self._is_age_in_range(patient_age, age_range):
                    warnings.append(f"For age {patient_age}: {adjustment}")
        
        return warnings
    
    def _is_age_in_range(self, age: int, age_range: str) -> bool:
        """Check if age falls within a range (e.g., '65-80', '80+', '<18')"""
        if age_range == '80+':
            return age >= 80
        elif age_range.startswith('<'):
            max_age = int(age_range[1:])
            return age < max_age
        elif '-' in age_range:
            min_age, max_age = map(int, age_range.split('-'))
            return min_age <= age <= max_age
        return False
    
    def _get_age_specific_recommendations(self, medications: List[Medication], patient_age: int) -> List[str]:
        """Get age-specific recommendations for medications"""
        recommendations = []
        
        # General age-based recommendations
        if patient_age < 18:
            recommendations.append("Pediatric dosing may be required - consult pediatric guidelines")
        elif patient_age >= 65:
            recommendations.append("Geriatric dosing considerations - may require reduced dosages")
            recommendations.append("Monitor for increased sensitivity to medications")
        
        # Specific medication recommendations based on age
        for medication in medications:
            drug_info = self.drug_database.search_drug(medication.name)
            if drug_info and drug_info.get('age_recommendations'):
                age_recs = drug_info['age_recommendations']
                for age_range, rec in age_recs.items():
                    if self._is_age_in_range(patient_age, age_range):
                        recommendations.append(f"{medication.name}: {rec}")
        
        return recommendations

class WatsonxAnalyzer:
    """Integrates with IBM Watsonx.ai for advanced prescription analysis"""
    
    def __init__(self, api_key: str, project_id: str, space_id: str = None):
        if not WATSONX_AVAILABLE:
            raise ImportError("IBM Watsonx.ai is not available. Install with: pip install ibm-watsonx-ai")
        
        self.api_key = api_key
        self.project_id = project_id
        self.space_id = space_id
        
        # Initialize credentials
        self.credentials = Credentials(
            url="https://us-south.ml.cloud.ibm.com",
            api_key=api_key
        )
        
        # Initialize model
        self.model_id = "ibm/granite-3-0-0-instruct"
        self.parameters = {
            "frequency_penalty": 0,
            "max_tokens": 2000,
            "presence_penalty": 0,
            "temperature": 0.1,
            "top_p": 1
        }
        
        self.model = ModelInference(
            model_id=self.model_id,
            params=self.parameters,
            credentials=self.credentials,
            project_id=self.project_id,
            space_id=self.space_id
        )
    
    def analyze_prescription(self, prescription: Prescription) -> Dict:
        """Use Watsonx.ai to analyze prescription for advanced insights"""
        try:
            # Format prescription for analysis
            prescription_text = self._format_prescription_for_analysis(prescription)
            
            # Create analysis prompt
            prompt = f"""
            Analyze the following medical prescription for potential issues, drug interactions, and recommendations:
            
            {prescription_text}
            
            Please provide:
            1. Any potential drug interactions
            2. Dosage concerns
            3. Contraindications
            4. General recommendations
            5. Alternative medications if applicable
            
            Format your response as JSON with the following structure:
            {{
                "drug_interactions": [],
                "dosage_concerns": [],
                "contraindications": [],
                "recommendations": [],
                "alternatives": []
            }}
            """
            
            # Generate response
            response = self.model.generate_text(prompt)
            
            # Parse response (simplified - in production, you'd want more robust parsing)
            return self._parse_analysis_response(response)
            
        except Exception as e:
            logger.error(f"Error in Watsonx analysis: {e}")
            return {
                "error": str(e),
                "drug_interactions": [],
                "dosage_concerns": [],
                "contraindications": [],
                "recommendations": [],
                "alternatives": []
            }
    
    def _format_prescription_for_analysis(self, prescription: Prescription) -> str:
        """Format prescription data for AI analysis"""
        formatted = f"""
        Patient: {prescription.patient_name}
        Doctor: {prescription.doctor_name}
        Date: {prescription.date}
        
        Medications:
        """
        
        for i, med in enumerate(prescription.medications, 1):
            formatted += f"""
        {i}. {med.name}
           - Dosage: {med.dosage}
           - Frequency: {med.frequency}
           - Duration: {med.duration}
           - Instructions: {med.instructions}
            """
        
        if prescription.additional_notes:
            formatted += f"\nAdditional Notes: {prescription.additional_notes}"
        
        return formatted
    
    def _parse_analysis_response(self, response: str) -> Dict:
        """Parse the AI response (simplified implementation)"""
        try:
            # Try to extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start != -1 and json_end != -1:
                json_str = response[json_start:json_end]
                return json.loads(json_str)
        except:
            pass
        
        # Fallback: return structured response
        return {
            "raw_response": response,
            "drug_interactions": [],
            "dosage_concerns": [],
            "contraindications": [],
            "recommendations": [],
            "alternatives": []
        }

class MedicalPrescriptionAnalyzer:
    """Main class that orchestrates the prescription analysis process"""
    
    def __init__(self, api_key: str = None, project_id: str = None, space_id: str = None):
        self.drug_database = DrugDatabase()
        self.parser = PrescriptionParser()
        self.validator = PrescriptionValidator(self.drug_database)
        
        # Initialize new modules
        self.image_processor = PrescriptionImageProcessor()
        self.allergy_checker = AllergyChecker()
        self.dosage_calculator = DosageCalculator()
        self.medication_scheduler = MedicationScheduler()
        self.patient_manager = PatientManager()

        # Initialize Hugging Face NER if transformers is available
        self.hf_ner = None
        try:
            if hf_available():
                self.hf_ner = HuggingFaceNER()
                logger.info("Hugging Face biomedical NER initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize Hugging Face NER: {e}")
        
        # Initialize Watsonx if credentials are provided and available
        self.watsonx_analyzer = None
        if api_key and project_id and WATSONX_AVAILABLE:
            try:
                self.watsonx_analyzer = WatsonxAnalyzer(api_key, project_id, space_id)
                logger.info("Watsonx.ai analyzer initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize Watsonx.ai analyzer: {e}")
        elif api_key and project_id and not WATSONX_AVAILABLE:
            logger.warning("Watsonx.ai credentials provided but module not available. Install with: pip install ibm-watsonx-ai")
    
    def analyze_prescription(self, prescription_text: str, patient_age: int = None) -> Dict:
        """Main method to analyze a prescription"""
        try:
            # Parse prescription
            prescription = self.parser.parse_prescription(prescription_text)
            logger.info(f"Parsed prescription for patient: {prescription.patient_name}")
            
            # Validate prescription with age consideration
            validation_result = self.validator.validate_prescription(prescription, patient_age)
            logger.info(f"Prescription validation completed. Valid: {validation_result.is_valid}")
            
            # AI analysis (if available)
            ai_analysis = {}
            if self.watsonx_analyzer:
                ai_analysis = self.watsonx_analyzer.analyze_prescription(prescription)
                logger.info("AI analysis completed")

            # Hugging Face NER entities (if available)
            hf_entities = []
            if self.hf_ner:
                try:
                    hf_entities = self.hf_ner.extract_entities(prescription_text)
                except Exception as e:
                    logger.warning(f"HF NER failed: {e}")
            
            # Compile results
            results = {
                "prescription": {
                    "patient_name": prescription.patient_name,
                    "doctor_name": prescription.doctor_name,
                    "date": prescription.date,
                    "patient_age": patient_age,
                    "medications": [
                        {
                            "name": med.name,
                            "dosage": med.dosage,
                            "frequency": med.frequency,
                            "duration": med.duration,
                            "instructions": med.instructions
                        } for med in prescription.medications
                    ],
                    "additional_notes": prescription.additional_notes
                },
                "validation": {
                    "is_valid": validation_result.is_valid,
                    "warnings": validation_result.warnings,
                    "errors": validation_result.errors,
                    "suggestions": validation_result.suggestions,
                    "drug_interactions": validation_result.drug_interactions
                },
                "ai_analysis": ai_analysis,
                "huggingface_entities": hf_entities,
                "timestamp": datetime.now().isoformat()
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error analyzing prescription: {e}")
            return {
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    def run_hf_ner(self, text: str) -> Dict:
        """Public helper to run Hugging Face biomedical NER on arbitrary text."""
        if not self.hf_ner:
            return {"available": False, "entities": [], "error": "transformers not installed"}
        try:
            entities = self.hf_ner.extract_entities(text)
            return {"available": True, "entities": entities}
        except Exception as e:
            logger.error(f"Error running HF NER: {e}")
            return {"available": True, "entities": [], "error": str(e)}
    
    def add_drug_to_database(self, drug_name: str, drug_info: Dict):
        """Add a drug to the database"""
        self.drug_database.add_drug(drug_name, drug_info)
        logger.info(f"Added drug '{drug_name}' to database")
    
    def get_drug_database(self) -> Dict:
        """Get the current drug database"""
        return self.drug_database.get_all_drugs()
    
    def analyze_prescription_image(self, image_data: bytes) -> Dict:
        """Analyze prescription from image using OCR"""
        try:
            # Process image and extract text
            image_result = self.image_processor.process_image(image_data)
            
            if not image_result["success"]:
                return {
                    "success": False,
                    "error": image_result.get("error", "Image processing failed"),
                    "extracted_text": ""
                }
            
            # Extract structured data
            structured_data = self.image_processor.extract_structured_data(image_result["extracted_text"])
            
            # Analyze the extracted prescription
            analysis_result = self.analyze_prescription(
                image_result["extracted_text"],
                patient_age=structured_data.get("patient_age")
            )
            
            return {
                "success": True,
                "image_quality": image_result["image_quality"],
                "confidence": image_result["confidence"],
                "extracted_text": image_result["extracted_text"],
                "structured_data": structured_data,
                "analysis": analysis_result
            }
            
        except Exception as e:
            logger.error(f"Error analyzing prescription image: {e}")
            return {
                "success": False,
                "error": str(e),
                "extracted_text": ""
            }
    
    def check_drug_allergies(self, medications: List[str], patient_allergies: List[str]) -> Dict:
        """Check for drug allergies and cross-reactions"""
        return self.allergy_checker.check_allergies(medications, patient_allergies)
    
    def calculate_dosage(self, drug_name: str, patient_info: PatientInfo, indication: str = "standard") -> Dict:
        """Calculate appropriate dosage for a drug"""
        result = self.dosage_calculator.calculate_dosage(drug_name, patient_info, indication)
        return {
            "drug_name": drug_name,
            "recommended_dosage": result.recommended_dosage,
            "dosage_unit": result.dosage_unit,
            "frequency": result.frequency,
            "total_daily_dose": result.total_daily_dose,
            "adjustments": result.adjustments,
            "warnings": result.warnings,
            "contraindications": result.contraindications
        }
    
    def add_medication_schedule(self, medication_name: str, dosage: str, frequency: str, 
                               start_time: str, duration_days: int, instructions: str = "") -> bool:
        """Add medication to schedule"""
        from datetime import time
        start_time_obj = datetime.strptime(start_time, "%H:%M").time()
        return self.medication_scheduler.add_medication_schedule(
            medication_name, dosage, frequency, start_time_obj, duration_days, instructions
        )
    
    def get_todays_schedule(self) -> List[Dict]:
        """Get today's medication schedule"""
        reminders = self.medication_scheduler.get_todays_schedule()
        return [
            {
                "medication_name": r.medication_name,
                "scheduled_time": r.scheduled_time.isoformat(),
                "dosage": r.dosage,
                "instructions": r.instructions,
                "reminder_type": r.reminder_type
            } for r in reminders
        ]
    
    def mark_medication_taken(self, medication_name: str, taken_time: str = None) -> bool:
        """Mark medication as taken"""
        taken_datetime = None
        if taken_time:
            taken_datetime = datetime.fromisoformat(taken_time)
        return self.medication_scheduler.mark_medication_taken(medication_name, taken_datetime)
    
    def add_patient(self, patient_data: Dict) -> bool:
        """Add a new patient"""
        try:
            # Convert string dates to date objects
            if 'date_of_birth' in patient_data:
                patient_data['date_of_birth'] = datetime.fromisoformat(patient_data['date_of_birth']).date()
            
            # Convert string enums to enum objects
            if 'gender' in patient_data:
                patient_data['gender'] = Gender(patient_data['gender'])
            if 'blood_type' in patient_data and patient_data['blood_type']:
                patient_data['blood_type'] = BloodType(patient_data['blood_type'])
            
            patient = PatientProfile(**patient_data)
            return self.patient_manager.add_patient(patient)
            
        except Exception as e:
            logger.error(f"Error adding patient: {e}")
            return False
    
    def get_patient(self, patient_id: str) -> Optional[Dict]:
        """Get patient by ID"""
        patient = self.patient_manager.get_patient(patient_id)
        if patient:
            return {
                "patient_id": patient.patient_id,
                "name": patient.full_name,
                "age": patient.age,
                "gender": patient.gender.value,
                "bmi": patient.bmi,
                "blood_type": patient.blood_type.value if patient.blood_type else None,
                "allergies": patient.allergies,
                "medical_conditions": patient.medical_conditions,
                "current_medications": patient.current_medications
            }
        return None
    
    def search_patients(self, query: str) -> List[Dict]:
        """Search patients by name or ID"""
        patients = self.patient_manager.search_patients(query)
        return [
            {
                "patient_id": p.patient_id,
                "name": p.full_name,
                "age": p.age,
                "gender": p.gender.value
            } for p in patients
        ]
    
    def get_patient_summary(self, patient_id: str) -> Dict:
        """Get comprehensive patient summary"""
        return self.patient_manager.get_patient_summary(patient_id)
    
    def get_drug_interaction_risks(self, patient_id: str, new_medication: str) -> List[str]:
        """Get drug interaction risks for new medication"""
        return self.patient_manager.get_drug_interaction_risks(patient_id, new_medication)
    
    def get_allergy_risks(self, patient_id: str, new_medication: str) -> List[str]:
        """Get allergy risks for new medication"""
        return self.patient_manager.get_allergy_risks(patient_id, new_medication)
    
    def generate_medication_report(self, patient_id: str) -> Dict:
        """Generate comprehensive medication report"""
        return self.patient_manager.generate_medication_report(patient_id)
    
    def get_advanced_analytics(self) -> Dict:
        """Get advanced analytics and insights"""
        try:
            # Get medication schedule summary
            schedule_summary = self.medication_scheduler.generate_medication_summary()
            
            # Get patient statistics
            patients = list(self.patient_manager.patients.values())
            patient_stats = {
                "total_patients": len(patients),
                "age_groups": {
                    "pediatric": len([p for p in patients if p.age < 18]),
                    "adult": len([p for p in patients if 18 <= p.age < 65]),
                    "elderly": len([p for p in patients if p.age >= 65])
                },
                "common_allergies": self._get_common_allergies(patients),
                "common_conditions": self._get_common_conditions()
            }
            
            # Get drug database statistics
            drug_stats = {
                "total_drugs": len(self.drug_database.get_all_drugs()),
                "drugs_with_age_restrictions": len([
                    drug for drug in self.drug_database.get_all_drugs().values()
                    if drug.get('age_restrictions')
                ])
            }
            
            return {
                "medication_schedule": schedule_summary,
                "patient_statistics": patient_stats,
                "drug_database": drug_stats,
                "system_health": {
                    "watsonx_available": WATSONX_AVAILABLE,
                    "modules_loaded": len([self.image_processor, self.allergy_checker, 
                                         self.dosage_calculator, self.medication_scheduler, 
                                         self.patient_manager])
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating analytics: {e}")
            return {"error": str(e)}
    
    def _get_common_allergies(self, patients: List[PatientProfile]) -> List[Dict]:
        """Get most common allergies across patients"""
        allergy_count = {}
        for patient in patients:
            for allergy in patient.allergies:
                allergy_count[allergy] = allergy_count.get(allergy, 0) + 1
        
        return [
            {"allergy": allergy, "count": count}
            for allergy, count in sorted(allergy_count.items(), key=lambda x: x[1], reverse=True)[:10]
        ]
    
    def _get_common_conditions(self) -> List[Dict]:
        """Get most common medical conditions"""
        condition_count = {}
        for conditions in self.patient_manager.medical_conditions.values():
            for condition in conditions:
                condition_count[condition.condition_name] = condition_count.get(condition.condition_name, 0) + 1
        
        return [
            {"condition": condition, "count": count}
            for condition, count in sorted(condition_count.items(), key=lambda x: x[1], reverse=True)[:10]
        ]

def main():
    """Main function for command-line usage"""
    print("Medical Prescription Analyzer")
    print("=" * 40)
    
    # Initialize analyzer (without Watsonx for now)
    analyzer = MedicalPrescriptionAnalyzer()
    
    # Sample prescription for testing
    sample_prescription = """
    Patient: John Doe
    Doctor: Dr. Smith
    Date: 12/15/2024
    
    Rx:
    1. Amoxicillin 500mg - Take twice daily for 7 days with food
    2. Ibuprofen 200mg - Take as needed for pain, maximum 3 times daily
    3. Metformin 1000mg - Take once daily with breakfast
    """
    
    print("Analyzing sample prescription...")
    results = analyzer.analyze_prescription(sample_prescription)
    
    print("\nAnalysis Results:")
    print(f"Patient: {results['prescription']['patient_name']}")
    print(f"Doctor: {results['prescription']['doctor_name']}")
    print(f"Valid: {results['validation']['is_valid']}")
    
    if results['validation']['warnings']:
        print("\nWarnings:")
        for warning in results['validation']['warnings']:
            print(f"  - {warning}")
    
    if results['validation']['errors']:
        print("\nErrors:")
        for error in results['validation']['errors']:
            print(f"  - {error}")
    
    if results['validation']['suggestions']:
        print("\nSuggestions:")
        for suggestion in results['validation']['suggestions']:
            print(f"  - {suggestion}")

if __name__ == "__main__":
    main()
