#!/usr/bin/env python3
"""
Drug Allergy Checking System
"""

import re
from typing import Dict, List, Optional, Set
import logging

logger = logging.getLogger(__name__)

class AllergyChecker:
    """Check for drug allergies and cross-reactions"""
    
    def __init__(self):
        self.allergy_database = self._initialize_allergy_database()
        self.cross_reactions = self._initialize_cross_reactions()
    
    def _initialize_allergy_database(self) -> Dict:
        """Initialize allergy database with common drug allergies"""
        return {
            "penicillin": {
                "allergen_type": "antibiotic",
                "cross_reactions": ["amoxicillin", "ampicillin", "cefalexin", "cefazolin"],
                "severity": "high",
                "symptoms": ["rash", "hives", "swelling", "anaphylaxis"],
                "alternatives": ["azithromycin", "clindamycin", "doxycycline", "vancomycin"]
            },
            "sulfa": {
                "allergen_type": "sulfonamide",
                "cross_reactions": ["sulfamethoxazole", "sulfasalazine", "furosemide", "hydrochlorothiazide"],
                "severity": "high",
                "symptoms": ["rash", "fever", "joint pain", "liver problems"],
                "alternatives": ["amoxicillin", "azithromycin", "doxycycline"]
            },
            "aspirin": {
                "allergen_type": "nsaid",
                "cross_reactions": ["ibuprofen", "naproxen", "diclofenac", "ketorolac"],
                "severity": "moderate",
                "symptoms": ["hives", "swelling", "asthma", "nasal polyps"],
                "alternatives": ["acetaminophen", "celecoxib", "meloxicam"]
            },
            "codeine": {
                "allergen_type": "opioid",
                "cross_reactions": ["morphine", "hydrocodone", "oxycodone", "tramadol"],
                "severity": "high",
                "symptoms": ["rash", "itching", "swelling", "difficulty breathing"],
                "alternatives": ["acetaminophen", "ibuprofen", "naproxen"]
            },
            "iodine": {
                "allergen_type": "contrast_agent",
                "cross_reactions": ["amiodarone", "povidone-iodine", "contrast_dye"],
                "severity": "high",
                "symptoms": ["rash", "swelling", "anaphylaxis"],
                "alternatives": ["gadolinium_contrast", "non_iodinated_contrast"]
            },
            "latex": {
                "allergen_type": "natural_rubber",
                "cross_reactions": ["banana", "avocado", "kiwi", "chestnut"],
                "severity": "moderate",
                "symptoms": ["rash", "itching", "swelling"],
                "alternatives": ["synthetic_materials", "non_latex_gloves"]
            }
        }
    
    def _initialize_cross_reactions(self) -> Dict:
        """Initialize cross-reaction database"""
        return {
            "beta_lactam": ["penicillin", "amoxicillin", "ampicillin", "cefalexin", "cefazolin", "imipenem"],
            "nsaid": ["aspirin", "ibuprofen", "naproxen", "diclofenac", "ketorolac", "indomethacin"],
            "opioid": ["morphine", "codeine", "hydrocodone", "oxycodone", "tramadol", "fentanyl"],
            "sulfonamide": ["sulfamethoxazole", "sulfasalazine", "furosemide", "hydrochlorothiazide", "acetazolamide"],
            "ace_inhibitor": ["lisinopril", "enalapril", "ramipril", "captopril", "fosinopril"],
            "statin": ["atorvastatin", "simvastatin", "lovastatin", "pravastatin", "rosuvastatin"]
        }
    
    def check_allergies(self, medications: List[str], patient_allergies: List[str]) -> Dict:
        """Check for drug allergies and cross-reactions"""
        results = {
            "has_allergies": False,
            "allergic_medications": [],
            "cross_reactions": [],
            "warnings": [],
            "alternatives": [],
            "severity": "none"
        }
        
        # Check direct allergies
        for medication in medications:
            med_lower = medication.lower()
            
            # Check if medication is directly allergic
            for allergy, info in self.allergy_database.items():
                if self._is_direct_allergy(med_lower, allergy, info):
                    results["has_allergies"] = True
                    results["allergic_medications"].append({
                        "medication": medication,
                        "allergen": allergy,
                        "severity": info["severity"],
                        "symptoms": info["symptoms"]
                    })
                    results["alternatives"].extend(info["alternatives"])
                    results["severity"] = self._get_highest_severity(results["severity"], info["severity"])
        
        # Check patient-reported allergies
        for allergy in patient_allergies:
            allergy_lower = allergy.lower()
            
            # Check for cross-reactions
            cross_reactions = self._find_cross_reactions(allergy_lower, medications)
            if cross_reactions:
                results["has_allergies"] = True
                results["cross_reactions"].extend(cross_reactions)
                results["severity"] = self._get_highest_severity(results["severity"], "moderate")
        
        # Generate warnings
        results["warnings"] = self._generate_allergy_warnings(results)
        
        return results
    
    def _is_direct_allergy(self, medication: str, allergen: str, info: Dict) -> bool:
        """Check if medication is directly allergic"""
        # Check if medication name contains allergen
        if allergen in medication:
            return True
        
        # Check cross-reactions
        if medication in info.get("cross_reactions", []):
            return True
        
        # Check drug class cross-reactions
        for drug_class, drugs in self.cross_reactions.items():
            if allergen in drugs and medication in drugs:
                return True
        
        return False
    
    def _find_cross_reactions(self, allergy: str, medications: List[str]) -> List[Dict]:
        """Find cross-reactions between patient allergy and medications"""
        cross_reactions = []
        
        # Check against allergy database
        for allergen, info in self.allergy_database.items():
            if allergy in allergen or allergen in allergy:
                for medication in medications:
                    if self._is_direct_allergy(medication.lower(), allergen, info):
                        cross_reactions.append({
                            "allergy": allergy,
                            "medication": medication,
                            "allergen": allergen,
                            "severity": info["severity"],
                            "type": "cross_reaction"
                        })
        
        # Check drug class cross-reactions
        for drug_class, drugs in self.cross_reactions.items():
            if any(allergy in drug for drug in drugs):
                for medication in medications:
                    if medication.lower() in drugs:
                        cross_reactions.append({
                            "allergy": allergy,
                            "medication": medication,
                            "allergen": drug_class,
                            "severity": "moderate",
                            "type": "drug_class_cross_reaction"
                        })
        
        return cross_reactions
    
    def _get_highest_severity(self, current: str, new: str) -> str:
        """Get the highest severity level"""
        severity_levels = {"none": 0, "low": 1, "moderate": 2, "high": 3, "critical": 4}
        current_level = severity_levels.get(current, 0)
        new_level = severity_levels.get(new, 0)
        
        if new_level > current_level:
            return new
        return current
    
    def _generate_allergy_warnings(self, results: Dict) -> List[str]:
        """Generate allergy warnings based on results"""
        warnings = []
        
        if results["allergic_medications"]:
            for med in results["allergic_medications"]:
                warnings.append(
                    f"⚠️ ALLERGY ALERT: {med['medication']} may cause allergic reaction "
                    f"(Severity: {med['severity'].upper()})"
                )
        
        if results["cross_reactions"]:
            for reaction in results["cross_reactions"]:
                warnings.append(
                    f"⚠️ CROSS-REACTION: {reaction['medication']} may cross-react with "
                    f"reported allergy to {reaction['allergy']}"
                )
        
        if results["severity"] == "high":
            warnings.append("🚨 HIGH SEVERITY: Immediate medical attention may be required")
        elif results["severity"] == "moderate":
            warnings.append("⚠️ MODERATE RISK: Monitor patient closely for allergic reactions")
        
        return warnings
    
    def get_allergy_alternatives(self, allergic_medication: str) -> List[str]:
        """Get alternative medications for allergic drug"""
        alternatives = []
        
        for allergen, info in self.allergy_database.items():
            if self._is_direct_allergy(allergic_medication.lower(), allergen, info):
                alternatives.extend(info["alternatives"])
        
        return list(set(alternatives))  # Remove duplicates
    
    def suggest_allergy_testing(self, medications: List[str]) -> List[str]:
        """Suggest allergy testing for high-risk medications"""
        high_risk_drugs = []
        
        for medication in medications:
            med_lower = medication.lower()
            
            # Check for high-risk drug classes
            if any(med_lower in drugs for drugs in self.cross_reactions.values()):
                high_risk_drugs.append(medication)
        
        suggestions = []
        if high_risk_drugs:
            suggestions.append(
                f"Consider allergy testing for: {', '.join(high_risk_drugs)}"
            )
        
        return suggestions
    
    def validate_allergy_entry(self, allergy: str) -> Dict:
        """Validate and suggest corrections for allergy entry"""
        suggestions = []
        corrected_allergy = allergy.lower().strip()
        
        # Check for common misspellings
        misspellings = {
            "penicilin": "penicillin",
            "sulfa": "sulfonamide",
            "aspirin": "aspirin",
            "codein": "codeine",
            "iodin": "iodine"
        }
        
        for misspelling, correct in misspellings.items():
            if misspelling in corrected_allergy:
                suggestions.append(f"Did you mean '{correct}'?")
                corrected_allergy = corrected_allergy.replace(misspelling, correct)
        
        # Check if allergy is in database
        is_recognized = any(
            corrected_allergy in allergen or allergen in corrected_allergy
            for allergen in self.allergy_database.keys()
        )
        
        return {
            "original": allergy,
            "corrected": corrected_allergy,
            "is_recognized": is_recognized,
            "suggestions": suggestions
        }
