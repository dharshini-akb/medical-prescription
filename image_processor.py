#!/usr/bin/env python3
"""
Image Processing and OCR for Prescription Analysis
"""

import cv2
import numpy as np
import pytesseract
from PIL import Image
import io
import base64
import logging
from typing import Dict, List, Optional, Tuple
import re

logger = logging.getLogger(__name__)

class PrescriptionImageProcessor:
    """Process prescription images and extract text using OCR"""
    
    def __init__(self):
        self.tesseract_config = '--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,:;()[]{}@#$%^&*+=<>?/|\\~`"\''
    
    def process_image(self, image_data: bytes) -> Dict:
        """Process prescription image and extract text"""
        try:
            # Load image
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Preprocess image for better OCR
            processed_image = self._preprocess_image(cv_image)
            
            # Extract text using OCR
            extracted_text = self._extract_text(processed_image)
            
            # Clean and structure the text
            cleaned_text = self._clean_extracted_text(extracted_text)
            
            return {
                "success": True,
                "extracted_text": cleaned_text,
                "confidence": self._calculate_confidence(extracted_text),
                "image_quality": self._assess_image_quality(cv_image)
            }
            
        except Exception as e:
            logger.error(f"Error processing image: {e}")
            return {
                "success": False,
                "error": str(e),
                "extracted_text": "",
                "confidence": 0
            }
    
    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for better OCR results"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        # Morphological operations to clean up the image
        kernel = np.ones((1, 1), np.uint8)
        cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        # Resize image if too small
        height, width = cleaned.shape
        if height < 300 or width < 300:
            scale_factor = max(300 / height, 300 / width)
            new_height = int(height * scale_factor)
            new_width = int(width * scale_factor)
            cleaned = cv2.resize(cleaned, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
        
        return cleaned
    
    def _extract_text(self, image: np.ndarray) -> str:
        """Extract text from processed image using OCR"""
        try:
            # Use Tesseract OCR
            text = pytesseract.image_to_string(image, config=self.tesseract_config)
            return text
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return ""
    
    def _clean_extracted_text(self, text: str) -> str:
        """Clean and structure extracted text"""
        # Remove extra whitespace
        cleaned = re.sub(r'\s+', ' ', text.strip())
        
        # Fix common OCR errors
        corrections = {
            '0': 'O',  # Common OCR mistake
            '1': 'I',  # In certain contexts
            '5': 'S',  # Sometimes
        }
        
        # Apply corrections selectively
        for wrong, correct in corrections.items():
            # Only replace in specific contexts
            if wrong == '0' and re.search(r'[A-Z]0[A-Z]', cleaned):
                cleaned = re.sub(r'([A-Z])0([A-Z])', r'\1O\2', cleaned)
        
        return cleaned
    
    def _calculate_confidence(self, text: str) -> float:
        """Calculate confidence score for extracted text"""
        if not text:
            return 0.0
        
        # Simple confidence calculation based on text characteristics
        confidence = 0.0
        
        # Check for medical terms
        medical_terms = ['mg', 'ml', 'tablet', 'capsule', 'daily', 'twice', 'patient', 'doctor', 'rx']
        medical_count = sum(1 for term in medical_terms if term.lower() in text.lower())
        confidence += (medical_count / len(medical_terms)) * 0.4
        
        # Check for dosage patterns
        dosage_patterns = re.findall(r'\d+\s*(mg|ml|mcg|g)', text.lower())
        confidence += min(len(dosage_patterns) * 0.1, 0.3)
        
        # Check for prescription structure
        if re.search(r'patient|doctor|rx|prescription', text.lower()):
            confidence += 0.3
        
        return min(confidence, 1.0)
    
    def _assess_image_quality(self, image: np.ndarray) -> Dict:
        """Assess the quality of the input image"""
        # Calculate image sharpness using Laplacian variance
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Calculate brightness
        brightness = np.mean(gray)
        
        # Calculate contrast
        contrast = np.std(gray)
        
        # Determine quality level
        if laplacian_var > 100 and 50 < brightness < 200 and contrast > 30:
            quality = "High"
        elif laplacian_var > 50 and 30 < brightness < 220 and contrast > 20:
            quality = "Medium"
        else:
            quality = "Low"
        
        return {
            "sharpness": laplacian_var,
            "brightness": brightness,
            "contrast": contrast,
            "quality_level": quality
        }
    
    def extract_structured_data(self, text: str) -> Dict:
        """Extract structured data from prescription text"""
        data = {
            "patient_name": self._extract_patient_name(text),
            "doctor_name": self._extract_doctor_name(text),
            "date": self._extract_date(text),
            "medications": self._extract_medications(text),
            "allergies": self._extract_allergies(text),
            "diagnosis": self._extract_diagnosis(text)
        }
        
        return data
    
    def _extract_patient_name(self, text: str) -> str:
        """Extract patient name from text"""
        patterns = [
            r'Patient:\s*([A-Za-z\s]+)',
            r'Name:\s*([A-Za-z\s]+)',
            r'Rx for:\s*([A-Za-z\s]+)',
            r'Patient Name:\s*([A-Za-z\s]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Unknown Patient"
    
    def _extract_doctor_name(self, text: str) -> str:
        """Extract doctor name from text"""
        patterns = [
            r'Dr\.\s*([A-Za-z\s]+)',
            r'Doctor:\s*([A-Za-z\s]+)',
            r'Prescribed by:\s*([A-Za-z\s]+)',
            r'Physician:\s*([A-Za-z\s]+)'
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
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'Prescribed:\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return "Unknown Date"
    
    def _extract_medications(self, text: str) -> List[Dict]:
        """Extract medication information from text"""
        medications = []
        
        # Split text into lines
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for medication patterns
            if self._is_medication_line(line):
                med_data = self._parse_medication_line(line)
                if med_data:
                    medications.append(med_data)
        
        return medications
    
    def _is_medication_line(self, line: str) -> bool:
        """Check if a line contains medication information"""
        medication_indicators = [
            'mg', 'ml', 'mcg', 'g', 'tablet', 'capsule', 'drops', 'cream', 'ointment',
            'take', 'twice', 'daily', 'weekly', 'monthly', 'as needed'
        ]
        
        return any(indicator in line.lower() for indicator in medication_indicators)
    
    def _parse_medication_line(self, line: str) -> Optional[Dict]:
        """Parse a single medication line"""
        try:
            # Extract medication name (everything before the first number)
            name_match = re.match(r'^([A-Za-z\s]+?)(?=\d)', line)
            medication_name = name_match.group(1).strip() if name_match else line.split()[0]
            
            # Extract dosage
            dosage_match = re.search(r'(\d+(?:\.\d+)?)\s*(mg|ml|mcg|g|tablets?|capsules?|drops?)', line, re.IGNORECASE)
            dosage = dosage_match.group(0) if dosage_match else ""
            
            # Extract frequency
            frequency_match = re.search(r'(once|twice|thrice|daily|weekly|monthly|as needed|every\s+\d+\s+hours?)', line, re.IGNORECASE)
            frequency = frequency_match.group(0) if frequency_match else ""
            
            # Extract duration
            duration_match = re.search(r'(for\s+\d+\s+(?:days?|weeks?|months?)|until\s+finished)', line, re.IGNORECASE)
            duration = duration_match.group(0) if duration_match else ""
            
            # Extract instructions
            instruction_match = re.search(r'(take|with|before|after|at|with\s+food|on\s+empty\s+stomach)', line, re.IGNORECASE)
            instructions = instruction_match.group(0) if instruction_match else ""
            
            return {
                "name": medication_name,
                "dosage": dosage,
                "frequency": frequency,
                "duration": duration,
                "instructions": instructions
            }
            
        except Exception as e:
            logger.error(f"Error parsing medication line: {e}")
            return None
    
    def _extract_allergies(self, text: str) -> List[str]:
        """Extract allergy information from text"""
        allergies = []
        
        # Look for allergy patterns
        allergy_patterns = [
            r'Allergies?:\s*([^.\n]+)',
            r'Known allergies?:\s*([^.\n]+)',
            r'Allergic to:\s*([^.\n]+)'
        ]
        
        for pattern in allergy_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                allergy_text = match.group(1).strip()
                # Split by common separators
                allergy_list = re.split(r'[,;]', allergy_text)
                allergies.extend([allergy.strip() for allergy in allergy_list if allergy.strip()])
        
        return allergies
    
    def _extract_diagnosis(self, text: str) -> str:
        """Extract diagnosis information from text"""
        patterns = [
            r'Diagnosis:\s*([^.\n]+)',
            r'Condition:\s*([^.\n]+)',
            r'For:\s*([^.\n]+)',
            r'Treatment for:\s*([^.\n]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Unknown Diagnosis"
