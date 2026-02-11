#!/usr/bin/env python3
"""
Intelligent Dosage Calculator
"""

import math
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class PatientInfo:
    """Patient information for dosage calculation"""
    age: int
    weight: float  # in kg
    height: float  # in cm
    gender: str  # 'male' or 'female'
    creatinine_clearance: Optional[float] = None  # in mL/min
    liver_function: str = "normal"  # normal, mild_impairment, moderate_impairment, severe_impairment

@dataclass
class DosageResult:
    """Result of dosage calculation"""
    recommended_dosage: float
    dosage_unit: str
    frequency: str
    total_daily_dose: float
    adjustments: List[str]
    warnings: List[str]
    contraindications: List[str]

class DosageCalculator:
    """Calculate appropriate dosages based on patient characteristics"""
    
    def __init__(self):
        self.drug_database = self._initialize_drug_database()
        self.dosing_rules = self._initialize_dosing_rules()
    
    def _initialize_drug_database(self) -> Dict:
        """Initialize drug-specific dosing information"""
        return {
            "amoxicillin": {
                "adult_dose": {"normal": 250, "severe": 500},
                "pediatric_dose": {"mg_per_kg": 25, "max_daily": 1000},
                "frequency": "every_8_hours",
                "adjustments": {
                    "renal_impairment": True,
                    "hepatic_impairment": False
                }
            },
            "ibuprofen": {
                "adult_dose": {"mild": 200, "moderate": 400, "severe": 600},
                "pediatric_dose": {"mg_per_kg": 5, "max_daily": 2400},
                "frequency": "every_6_hours",
                "adjustments": {
                    "renal_impairment": True,
                    "hepatic_impairment": True,
                    "elderly": True
                }
            },
            "metformin": {
                "adult_dose": {"starting": 500, "max": 2000},
                "pediatric_dose": {"mg_per_kg": 10, "max_daily": 2000},
                "frequency": "twice_daily",
                "adjustments": {
                    "renal_impairment": True,
                    "hepatic_impairment": True,
                    "elderly": True
                }
            },
            "warfarin": {
                "adult_dose": {"starting": 5, "maintenance": 2.5},
                "pediatric_dose": {"mg_per_kg": 0.1, "max_daily": 10},
                "frequency": "once_daily",
                "adjustments": {
                    "renal_impairment": False,
                    "hepatic_impairment": True,
                    "elderly": True
                }
            }
        }
    
    def _initialize_dosing_rules(self) -> Dict:
        """Initialize general dosing rules"""
        return {
            "pediatric_age_cutoff": 18,
            "elderly_age_cutoff": 65,
            "weight_based_dosing": {
                "min_weight": 10,  # kg
                "max_weight": 150  # kg
            },
            "renal_dosing": {
                "mild_impairment": {"gfr": 60, "adjustment": 0.75},
                "moderate_impairment": {"gfr": 30, "adjustment": 0.5},
                "severe_impairment": {"gfr": 15, "adjustment": 0.25}
            },
            "hepatic_dosing": {
                "mild_impairment": {"adjustment": 0.75},
                "moderate_impairment": {"adjustment": 0.5},
                "severe_impairment": {"adjustment": 0.25}
            }
        }
    
    def calculate_dosage(self, drug_name: str, patient: PatientInfo, 
                        indication: str = "standard") -> DosageResult:
        """Calculate appropriate dosage for a drug"""
        try:
            drug_info = self.drug_database.get(drug_name.lower())
            if not drug_info:
                return self._create_error_result(f"Drug {drug_name} not found in database")
            
            # Determine if pediatric or adult dosing
            if patient.age < self.dosing_rules["pediatric_age_cutoff"]:
                return self._calculate_pediatric_dosage(drug_name, drug_info, patient, indication)
            else:
                return self._calculate_adult_dosage(drug_name, drug_info, patient, indication)
                
        except Exception as e:
            logger.error(f"Error calculating dosage: {e}")
            return self._create_error_result(str(e))
    
    def _calculate_pediatric_dosage(self, drug_name: str, drug_info: Dict, 
                                   patient: PatientInfo, indication: str) -> DosageResult:
        """Calculate pediatric dosage"""
        adjustments = []
        warnings = []
        contraindications = []
        
        # Get base pediatric dose
        if "mg_per_kg" in drug_info["pediatric_dose"]:
            mg_per_kg = drug_info["pediatric_dose"]["mg_per_kg"]
            max_daily = drug_info["pediatric_dose"].get("max_daily", float('inf'))
            
            # Calculate weight-based dose
            single_dose = patient.weight * mg_per_kg
            daily_dose = single_dose * self._get_frequency_multiplier(drug_info["frequency"])
            
            # Apply maximum daily dose limit
            if daily_dose > max_daily:
                daily_dose = max_daily
                single_dose = daily_dose / self._get_frequency_multiplier(drug_info["frequency"])
                adjustments.append(f"Adjusted to maximum daily dose of {max_daily}mg")
            
            # Age-specific adjustments
            if patient.age < 2:
                single_dose *= 0.75  # Reduce dose for infants
                adjustments.append("Reduced dose for infant (age < 2 years)")
                warnings.append("Monitor closely - infants may be more sensitive")
            elif patient.age < 6:
                single_dose *= 0.85  # Slight reduction for young children
                adjustments.append("Slight dose reduction for young child (age < 6 years)")
            
            # Weight-based warnings
            if patient.weight < 10:
                warnings.append("Very low weight - consider alternative dosing method")
            elif patient.weight > 70:
                warnings.append("High weight for age - verify weight and consider adult dosing")
            
        else:
            return self._create_error_result("Pediatric dosing not available for this drug")
        
        # Apply organ function adjustments
        if drug_info["adjustments"]["renal_impairment"] and patient.creatinine_clearance:
            adjustment_factor = self._get_renal_adjustment(patient.creatinine_clearance)
            single_dose *= adjustment_factor
            adjustments.append(f"Renal adjustment: {adjustment_factor:.2f}x")
        
        if drug_info["adjustments"]["hepatic_impairment"] and patient.liver_function != "normal":
            adjustment_factor = self._get_hepatic_adjustment(patient.liver_function)
            single_dose *= adjustment_factor
            adjustments.append(f"Hepatic adjustment: {adjustment_factor:.2f}x")
        
        return DosageResult(
            recommended_dosage=round(single_dose, 1),
            dosage_unit="mg",
            frequency=drug_info["frequency"],
            total_daily_dose=round(single_dose * self._get_frequency_multiplier(drug_info["frequency"]), 1),
            adjustments=adjustments,
            warnings=warnings,
            contraindications=contraindications
        )
    
    def _calculate_adult_dosage(self, drug_name: str, drug_info: Dict, 
                               patient: PatientInfo, indication: str) -> DosageResult:
        """Calculate adult dosage"""
        adjustments = []
        warnings = []
        contraindications = []
        
        # Get base adult dose
        adult_doses = drug_info["adult_dose"]
        
        # Select dose based on indication severity
        if indication == "mild":
            base_dose = adult_doses.get("mild", adult_doses.get("normal", adult_doses.get("starting", 250)))
        elif indication == "severe":
            base_dose = adult_doses.get("severe", adult_doses.get("max", adult_doses.get("normal", 500)))
        else:
            base_dose = adult_doses.get("normal", adult_doses.get("starting", 250))
        
        single_dose = base_dose
        
        # Elderly adjustments
        if patient.age >= self.dosing_rules["elderly_age_cutoff"] and drug_info["adjustments"]["elderly"]:
            single_dose *= 0.75  # 25% reduction for elderly
            adjustments.append("25% dose reduction for elderly patient")
            warnings.append("Monitor for increased sensitivity in elderly")
        
        # Weight-based adjustments for very low or high weight
        if patient.weight < 50:
            single_dose *= 0.8  # Reduce dose for low weight
            adjustments.append("Dose reduced for low body weight")
            warnings.append("Consider weight-based dosing")
        elif patient.weight > 100:
            single_dose *= 1.1  # Slight increase for high weight
            adjustments.append("Slight dose increase for high body weight")
        
        # Organ function adjustments
        if drug_info["adjustments"]["renal_impairment"] and patient.creatinine_clearance:
            adjustment_factor = self._get_renal_adjustment(patient.creatinine_clearance)
            single_dose *= adjustment_factor
            adjustments.append(f"Renal adjustment: {adjustment_factor:.2f}x")
            
            if patient.creatinine_clearance < 30:
                warnings.append("Severe renal impairment - monitor drug levels")
        
        if drug_info["adjustments"]["hepatic_impairment"] and patient.liver_function != "normal":
            adjustment_factor = self._get_hepatic_adjustment(patient.liver_function)
            single_dose *= adjustment_factor
            adjustments.append(f"Hepatic adjustment: {adjustment_factor:.2f}x")
            
            if patient.liver_function == "severe_impairment":
                warnings.append("Severe hepatic impairment - consider alternative")
                contraindications.append("Severe hepatic impairment")
        
        return DosageResult(
            recommended_dosage=round(single_dose, 1),
            dosage_unit="mg",
            frequency=drug_info["frequency"],
            total_daily_dose=round(single_dose * self._get_frequency_multiplier(drug_info["frequency"]), 1),
            adjustments=adjustments,
            warnings=warnings,
            contraindications=contraindications
        )
    
    def _get_frequency_multiplier(self, frequency: str) -> int:
        """Get multiplier for daily dose calculation"""
        frequency_map = {
            "once_daily": 1,
            "twice_daily": 2,
            "every_8_hours": 3,
            "every_6_hours": 4,
            "every_4_hours": 6,
            "every_12_hours": 2
        }
        return frequency_map.get(frequency, 1)
    
    def _get_renal_adjustment(self, creatinine_clearance: float) -> float:
        """Get renal adjustment factor based on creatinine clearance"""
        if creatinine_clearance >= 60:
            return 1.0
        elif creatinine_clearance >= 30:
            return 0.75
        elif creatinine_clearance >= 15:
            return 0.5
        else:
            return 0.25
    
    def _get_hepatic_adjustment(self, liver_function: str) -> float:
        """Get hepatic adjustment factor"""
        adjustment_map = {
            "normal": 1.0,
            "mild_impairment": 0.75,
            "moderate_impairment": 0.5,
            "severe_impairment": 0.25
        }
        return adjustment_map.get(liver_function, 1.0)
    
    def _create_error_result(self, error_message: str) -> DosageResult:
        """Create error result"""
        return DosageResult(
            recommended_dosage=0,
            dosage_unit="mg",
            frequency="unknown",
            total_daily_dose=0,
            adjustments=[],
            warnings=[f"Error: {error_message}"],
            contraindications=[]
        )
    
    def calculate_creatinine_clearance(self, age: int, weight: float, 
                                     serum_creatinine: float, gender: str) -> float:
        """Calculate creatinine clearance using Cockcroft-Gault equation"""
        if gender.lower() == "male":
            factor = 1.0
        else:
            factor = 0.85
        
        crcl = ((140 - age) * weight * factor) / (72 * serum_creatinine)
        return round(crcl, 1)
    
    def suggest_dosage_monitoring(self, drug_name: str, patient: PatientInfo) -> List[str]:
        """Suggest monitoring parameters for specific drugs"""
        monitoring_suggestions = []
        
        # Drug-specific monitoring
        if drug_name.lower() == "warfarin":
            monitoring_suggestions.extend([
                "Monitor INR regularly (target 2-3 for most indications)",
                "Check for bleeding signs and symptoms",
                "Monitor for drug interactions"
            ])
        elif drug_name.lower() == "digoxin":
            monitoring_suggestions.extend([
                "Monitor serum digoxin levels",
                "Check for signs of toxicity (nausea, vomiting, visual changes)",
                "Monitor heart rate and rhythm"
            ])
        elif drug_name.lower() in ["metformin", "glipizide", "insulin"]:
            monitoring_suggestions.extend([
                "Monitor blood glucose levels",
                "Check for signs of hypoglycemia",
                "Monitor HbA1c every 3-6 months"
            ])
        
        # Patient-specific monitoring
        if patient.age >= 65:
            monitoring_suggestions.append("Increased monitoring for elderly patient")
        
        if patient.creatinine_clearance and patient.creatinine_clearance < 60:
            monitoring_suggestions.append("Monitor renal function closely")
        
        if patient.liver_function != "normal":
            monitoring_suggestions.append("Monitor liver function tests")
        
        return monitoring_suggestions
