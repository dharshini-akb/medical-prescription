#!/usr/bin/env python3
"""
Patient Profile Management System
"""

from datetime import datetime, date
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, asdict
import json
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class Gender(Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class BloodType(Enum):
    A_POSITIVE = "A+"
    A_NEGATIVE = "A-"
    B_POSITIVE = "B+"
    B_NEGATIVE = "B-"
    AB_POSITIVE = "AB+"
    AB_NEGATIVE = "AB-"
    O_POSITIVE = "O+"
    O_NEGATIVE = "O-"

@dataclass
class PatientProfile:
    """Comprehensive patient profile"""
    patient_id: str
    first_name: str
    last_name: str
    date_of_birth: date
    gender: Gender
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    blood_type: Optional[BloodType] = None
    height: Optional[float] = None  # in cm
    weight: Optional[float] = None  # in kg
    allergies: List[str] = None
    medical_conditions: List[str] = None
    current_medications: List[str] = None
    insurance_info: Optional[Dict] = None
    created_at: datetime = None
    updated_at: datetime = None
    
    def __post_init__(self):
        if self.allergies is None:
            self.allergies = []
        if self.medical_conditions is None:
            self.medical_conditions = []
        if self.current_medications is None:
            self.current_medications = []
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
    
    @property
    def age(self) -> int:
        """Calculate current age"""
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )
    
    @property
    def bmi(self) -> Optional[float]:
        """Calculate BMI if height and weight are available"""
        if self.height and self.weight:
            height_m = self.height / 100
            return round(self.weight / (height_m ** 2), 1)
        return None
    
    @property
    def full_name(self) -> str:
        """Get full name"""
        return f"{self.first_name} {self.last_name}"

@dataclass
class PrescriptionHistory:
    """Prescription history entry"""
    prescription_id: str
    patient_id: str
    date_prescribed: date
    doctor_name: str
    medications: List[Dict]
    diagnosis: Optional[str] = None
    notes: Optional[str] = None
    is_active: bool = True

@dataclass
class MedicalCondition:
    """Medical condition information"""
    condition_name: str
    diagnosis_date: date
    severity: str  # mild, moderate, severe
    status: str  # active, resolved, chronic
    notes: Optional[str] = None
    medications: List[str] = None
    
    def __post_init__(self):
        if self.medications is None:
            self.medications = []

class PatientManager:
    """Manage patient profiles and medical history"""
    
    def __init__(self, data_file: str = "patient_data.json"):
        self.data_file = data_file
        self.patients: Dict[str, PatientProfile] = {}
        self.prescription_history: List[PrescriptionHistory] = []
        self.medical_conditions: Dict[str, List[MedicalCondition]] = {}  # patient_id -> conditions
        self.load_data()
    
    def load_data(self):
        """Load patient data from file"""
        try:
            with open(self.data_file, 'r') as f:
                data = json.load(f)
            
            # Load patients
            for patient_data in data.get("patients", []):
                patient = self._dict_to_patient(patient_data)
                self.patients[patient.patient_id] = patient
            
            # Load prescription history
            for rx_data in data.get("prescription_history", []):
                rx = PrescriptionHistory(**rx_data)
                self.prescription_history.append(rx)
            
            # Load medical conditions
            for patient_id, conditions_data in data.get("medical_conditions", {}).items():
                conditions = [MedicalCondition(**cond) for cond in conditions_data]
                self.medical_conditions[patient_id] = conditions
                
        except FileNotFoundError:
            logger.info("No existing data file found, starting fresh")
        except Exception as e:
            logger.error(f"Error loading data: {e}")
    
    def save_data(self):
        """Save patient data to file"""
        try:
            data = {
                "patients": [self._patient_to_dict(patient) for patient in self.patients.values()],
                "prescription_history": [asdict(rx) for rx in self.prescription_history],
                "medical_conditions": {
                    patient_id: [asdict(cond) for cond in conditions]
                    for patient_id, conditions in self.medical_conditions.items()
                }
            }
            
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
                
        except Exception as e:
            logger.error(f"Error saving data: {e}")
    
    def _dict_to_patient(self, data: Dict) -> PatientProfile:
        """Convert dictionary to PatientProfile"""
        # Convert date strings back to date objects
        if 'date_of_birth' in data:
            data['date_of_birth'] = datetime.fromisoformat(data['date_of_birth']).date()
        
        # Convert enum strings back to enums
        if 'gender' in data:
            data['gender'] = Gender(data['gender'])
        if 'blood_type' in data and data['blood_type']:
            data['blood_type'] = BloodType(data['blood_type'])
        
        # Convert datetime strings
        if 'created_at' in data:
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if 'updated_at' in data:
            data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        
        return PatientProfile(**data)
    
    def _patient_to_dict(self, patient: PatientProfile) -> Dict:
        """Convert PatientProfile to dictionary"""
        data = asdict(patient)
        # Convert enums to strings
        data['gender'] = patient.gender.value
        if patient.blood_type:
            data['blood_type'] = patient.blood_type.value
        return data
    
    def add_patient(self, patient: PatientProfile) -> bool:
        """Add a new patient"""
        try:
            if patient.patient_id in self.patients:
                logger.warning(f"Patient {patient.patient_id} already exists")
                return False
            
            self.patients[patient.patient_id] = patient
            self.save_data()
            logger.info(f"Added patient {patient.full_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding patient: {e}")
            return False
    
    def get_patient(self, patient_id: str) -> Optional[PatientProfile]:
        """Get patient by ID"""
        return self.patients.get(patient_id)
    
    def search_patients(self, query: str) -> List[PatientProfile]:
        """Search patients by name or ID"""
        query_lower = query.lower()
        results = []
        
        for patient in self.patients.values():
            if (query_lower in patient.first_name.lower() or
                query_lower in patient.last_name.lower() or
                query_lower in patient.full_name.lower() or
                query_lower in patient.patient_id.lower()):
                results.append(patient)
        
        return results
    
    def update_patient(self, patient_id: str, updates: Dict) -> bool:
        """Update patient information"""
        try:
            if patient_id not in self.patients:
                return False
            
            patient = self.patients[patient_id]
            
            # Update fields
            for key, value in updates.items():
                if hasattr(patient, key):
                    setattr(patient, key, value)
            
            patient.updated_at = datetime.now()
            self.save_data()
            return True
            
        except Exception as e:
            logger.error(f"Error updating patient: {e}")
            return False
    
    def add_allergy(self, patient_id: str, allergy: str) -> bool:
        """Add allergy to patient profile"""
        if patient_id not in self.patients:
            return False
        
        patient = self.patients[patient_id]
        if allergy not in patient.allergies:
            patient.allergies.append(allergy)
            patient.updated_at = datetime.now()
            self.save_data()
            return True
        
        return False
    
    def remove_allergy(self, patient_id: str, allergy: str) -> bool:
        """Remove allergy from patient profile"""
        if patient_id not in self.patients:
            return False
        
        patient = self.patients[patient_id]
        if allergy in patient.allergies:
            patient.allergies.remove(allergy)
            patient.updated_at = datetime.now()
            self.save_data()
            return True
        
        return False
    
    def add_medical_condition(self, patient_id: str, condition: MedicalCondition) -> bool:
        """Add medical condition to patient"""
        try:
            if patient_id not in self.medical_conditions:
                self.medical_conditions[patient_id] = []
            
            self.medical_conditions[patient_id].append(condition)
            self.save_data()
            return True
            
        except Exception as e:
            logger.error(f"Error adding medical condition: {e}")
            return False
    
    def get_medical_conditions(self, patient_id: str) -> List[MedicalCondition]:
        """Get medical conditions for patient"""
        return self.medical_conditions.get(patient_id, [])
    
    def add_prescription(self, prescription: PrescriptionHistory) -> bool:
        """Add prescription to history"""
        try:
            self.prescription_history.append(prescription)
            self.save_data()
            return True
            
        except Exception as e:
            logger.error(f"Error adding prescription: {e}")
            return False
    
    def get_prescription_history(self, patient_id: str) -> List[PrescriptionHistory]:
        """Get prescription history for patient"""
        return [rx for rx in self.prescription_history if rx.patient_id == patient_id]
    
    def get_active_prescriptions(self, patient_id: str) -> List[PrescriptionHistory]:
        """Get active prescriptions for patient"""
        return [rx for rx in self.prescription_history 
                if rx.patient_id == patient_id and rx.is_active]
    
    def get_patient_summary(self, patient_id: str) -> Dict:
        """Get comprehensive patient summary"""
        patient = self.get_patient(patient_id)
        if not patient:
            return {}
        
        conditions = self.get_medical_conditions(patient_id)
        prescriptions = self.get_prescription_history(patient_id)
        active_prescriptions = self.get_active_prescriptions(patient_id)
        
        return {
            "patient_info": {
                "name": patient.full_name,
                "age": patient.age,
                "gender": patient.gender.value,
                "bmi": patient.bmi,
                "blood_type": patient.blood_type.value if patient.blood_type else None
            },
            "allergies": patient.allergies,
            "medical_conditions": [
                {
                    "condition": cond.condition_name,
                    "severity": cond.severity,
                    "status": cond.status,
                    "diagnosis_date": cond.diagnosis_date.isoformat()
                } for cond in conditions
            ],
            "prescription_summary": {
                "total_prescriptions": len(prescriptions),
                "active_prescriptions": len(active_prescriptions),
                "recent_prescriptions": [
                    {
                        "date": rx.date_prescribed.isoformat(),
                        "doctor": rx.doctor_name,
                        "medications": len(rx.medications)
                    } for rx in sorted(prescriptions, key=lambda x: x.date_prescribed, reverse=True)[:5]
                ]
            }
        }
    
    def get_drug_interaction_risks(self, patient_id: str, new_medication: str) -> List[str]:
        """Get drug interaction risks for new medication"""
        patient = self.get_patient(patient_id)
        if not patient:
            return []
        
        risks = []
        current_meds = patient.current_medications
        
        # Simple interaction checking
        interaction_pairs = [
            ("warfarin", "aspirin"),
            ("warfarin", "ibuprofen"),
            ("digoxin", "furosemide"),
            ("metformin", "alcohol")
        ]
        
        for med1, med2 in interaction_pairs:
            if (new_medication.lower() == med1 and med2 in current_meds) or \
               (new_medication.lower() == med2 and med1 in current_meds):
                risks.append(f"Potential interaction between {med1} and {med2}")
        
        return risks
    
    def get_allergy_risks(self, patient_id: str, new_medication: str) -> List[str]:
        """Get allergy risks for new medication"""
        patient = self.get_patient(patient_id)
        if not patient:
            return []
        
        risks = []
        
        # Check for known cross-reactions
        cross_reactions = {
            "penicillin": ["amoxicillin", "ampicillin"],
            "sulfa": ["sulfamethoxazole", "furosemide"],
            "aspirin": ["ibuprofen", "naproxen"]
        }
        
        for allergy in patient.allergies:
            allergy_lower = allergy.lower()
            if allergy_lower in cross_reactions:
                for cross_med in cross_reactions[allergy_lower]:
                    if cross_med in new_medication.lower():
                        risks.append(f"Cross-reaction risk: {new_medication} may react with {allergy} allergy")
        
        return risks
    
    def generate_medication_report(self, patient_id: str) -> Dict:
        """Generate comprehensive medication report"""
        patient = self.get_patient(patient_id)
        if not patient:
            return {}
        
        active_prescriptions = self.get_active_prescriptions(patient_id)
        conditions = self.get_medical_conditions(patient_id)
        
        # Analyze medication patterns
        medication_frequency = {}
        for rx in active_prescriptions:
            for med in rx.medications:
                med_name = med.get("name", "Unknown")
                medication_frequency[med_name] = medication_frequency.get(med_name, 0) + 1
        
        return {
            "patient_name": patient.full_name,
            "report_date": datetime.now().isoformat(),
            "demographics": {
                "age": patient.age,
                "gender": patient.gender.value,
                "bmi": patient.bmi
            },
            "current_medications": list(medication_frequency.keys()),
            "medication_count": len(medication_frequency),
            "allergies": patient.allergies,
            "active_conditions": [c.condition_name for c in conditions if c.status == "active"],
            "recent_prescriptions": len([rx for rx in active_prescriptions 
                                       if (datetime.now().date() - rx.date_prescribed).days <= 30]),
            "recommendations": self._generate_recommendations(patient, active_prescriptions, conditions)
        }
    
    def _generate_recommendations(self, patient: PatientProfile, 
                                prescriptions: List[PrescriptionHistory],
                                conditions: List[MedicalCondition]) -> List[str]:
        """Generate medication recommendations"""
        recommendations = []
        
        # Age-based recommendations
        if patient.age >= 65:
            recommendations.append("Consider geriatric dosing adjustments")
            recommendations.append("Monitor for increased medication sensitivity")
        
        # BMI-based recommendations
        if patient.bmi and patient.bmi > 30:
            recommendations.append("Consider weight-based dosing for certain medications")
        
        # Multiple medications
        if len(prescriptions) > 5:
            recommendations.append("High medication count - consider medication review")
        
        # Chronic conditions
        chronic_conditions = [c for c in conditions if c.status == "chronic"]
        if len(chronic_conditions) > 3:
            recommendations.append("Multiple chronic conditions - coordinate care")
        
        return recommendations
