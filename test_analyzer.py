#!/usr/bin/env python3
"""
Test suite for Medical Prescription Analyzer
"""

import unittest
import json
import os
import tempfile
from medical_prescription_analyzer import (
    MedicalPrescriptionAnalyzer,
    PrescriptionParser,
    PrescriptionValidator,
    DrugDatabase,
    Medication,
    Prescription
)

class TestPrescriptionParser(unittest.TestCase):
    """Test cases for PrescriptionParser"""
    
    def setUp(self):
        self.parser = PrescriptionParser()
    
    def test_parse_simple_prescription(self):
        """Test parsing a simple prescription"""
        prescription_text = """
        Patient: John Doe
        Doctor: Dr. Smith
        Date: 12/15/2024
        
        Rx:
        1. Amoxicillin 500mg - Take twice daily for 7 days with food
        """
        
        prescription = self.parser.parse_prescription(prescription_text)
        
        self.assertEqual(prescription.patient_name, "John Doe")
        self.assertEqual(prescription.doctor_name, "Dr. Smith")
        self.assertEqual(prescription.date, "12/15/2024")
        self.assertEqual(len(prescription.medications), 1)
        
        medication = prescription.medications[0]
        self.assertEqual(medication.name, "Amoxicillin")
        self.assertEqual(medication.dosage, "500mg")
        self.assertEqual(medication.frequency, "twice daily")
        self.assertEqual(medication.duration, "for 7 days")
        self.assertEqual(medication.instructions, "with food")
    
    def test_parse_multiple_medications(self):
        """Test parsing prescription with multiple medications"""
        prescription_text = """
        Patient: Jane Smith
        Doctor: Dr. Johnson
        
        Rx:
        1. Metformin 1000mg - Take once daily with breakfast
        2. Ibuprofen 200mg - Take as needed for pain
        """
        
        prescription = self.parser.parse_prescription(prescription_text)
        
        self.assertEqual(len(prescription.medications), 2)
        self.assertEqual(prescription.medications[0].name, "Metformin")
        self.assertEqual(prescription.medications[1].name, "Ibuprofen")
    
    def test_extract_patient_name(self):
        """Test patient name extraction"""
        test_cases = [
            ("Patient: John Doe", "John Doe"),
            ("Name: Jane Smith", "Jane Smith"),
            ("Rx for: Bob Wilson", "Bob Wilson"),
            ("No patient info", "Unknown Patient")
        ]
        
        for text, expected in test_cases:
            with self.subTest(text=text):
                result = self.parser._extract_patient_name(text)
                self.assertEqual(result, expected)
    
    def test_extract_doctor_name(self):
        """Test doctor name extraction"""
        test_cases = [
            ("Dr. Smith", "Dr. Smith"),
            ("Doctor: Dr. Johnson", "Dr. Johnson"),
            ("Prescribed by: Dr. Brown", "Dr. Brown"),
            ("No doctor info", "Unknown Doctor")
        ]
        
        for text, expected in test_cases:
            with self.subTest(text=text):
                result = self.parser._extract_doctor_name(text)
                self.assertEqual(result, expected)

class TestDrugDatabase(unittest.TestCase):
    """Test cases for DrugDatabase"""
    
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.database = DrugDatabase(self.temp_file.name)
    
    def tearDown(self):
        os.unlink(self.temp_file.name)
    
    def test_add_and_search_drug(self):
        """Test adding and searching for drugs"""
        drug_info = {
            "generic_name": "Test Drug",
            "max_dosage": "1000",
            "description": "Test medication"
        }
        
        self.database.add_drug("test_drug", drug_info)
        
        result = self.database.search_drug("test_drug")
        self.assertIsNotNone(result)
        self.assertEqual(result["generic_name"], "Test Drug")
    
    def test_search_nonexistent_drug(self):
        """Test searching for non-existent drug"""
        result = self.database.search_drug("nonexistent")
        self.assertIsNone(result)
    
    def test_case_insensitive_search(self):
        """Test case-insensitive drug search"""
        drug_info = {"name": "Test Drug"}
        self.database.add_drug("TestDrug", drug_info)
        
        result = self.database.search_drug("testdrug")
        self.assertIsNotNone(result)
        
        result = self.database.search_drug("TESTDRUG")
        self.assertIsNotNone(result)

class TestPrescriptionValidator(unittest.TestCase):
    """Test cases for PrescriptionValidator"""
    
    def setUp(self):
        self.database = DrugDatabase()
        self.validator = PrescriptionValidator(self.database)
        
        # Add test drugs to database
        self.database.add_drug("amoxicillin", {
            "max_dosage": "1000",
            "description": "Antibiotic"
        })
        self.database.add_drug("ibuprofen", {
            "max_dosage": "2400",
            "description": "Pain reliever"
        })
    
    def test_validate_known_medication(self):
        """Test validation of known medication"""
        medication = Medication(
            name="amoxicillin",
            dosage="500mg",
            frequency="twice daily",
            duration="7 days",
            instructions="with food"
        )
        
        prescription = Prescription(
            patient_name="Test Patient",
            doctor_name="Test Doctor",
            date="12/15/2024",
            medications=[medication]
        )
        
        result = self.validator.validate_prescription(prescription)
        
        self.assertTrue(result.is_valid)
        self.assertEqual(len(result.errors), 0)
    
    def test_validate_unknown_medication(self):
        """Test validation of unknown medication"""
        medication = Medication(
            name="unknown_drug",
            dosage="100mg",
            frequency="daily",
            duration="7 days",
            instructions="as directed"
        )
        
        prescription = Prescription(
            patient_name="Test Patient",
            doctor_name="Test Doctor",
            date="12/15/2024",
            medications=[medication]
        )
        
        result = self.validator.validate_prescription(prescription)
        
        self.assertTrue(result.is_valid)  # Should still be valid, just with warnings
        self.assertTrue(len(result.warnings) > 0)
        self.assertTrue(any("not found in database" in warning for warning in result.warnings))
    
    def test_check_drug_interactions(self):
        """Test drug interaction checking"""
        medications = [
            Medication(name="warfarin", dosage="5mg", frequency="daily", duration="ongoing", instructions=""),
            Medication(name="aspirin", dosage="81mg", frequency="daily", duration="ongoing", instructions="")
        ]
        
        interactions = self.validator._check_drug_interactions(medications)
        
        self.assertTrue(len(interactions) > 0)
        self.assertTrue(any("warfarin" in interaction and "aspirin" in interaction for interaction in interactions))

class TestMedicalPrescriptionAnalyzer(unittest.TestCase):
    """Test cases for MedicalPrescriptionAnalyzer"""
    
    def setUp(self):
        self.analyzer = MedicalPrescriptionAnalyzer()
    
    def test_analyze_simple_prescription(self):
        """Test analyzing a simple prescription"""
        prescription_text = """
        Patient: Test Patient
        Doctor: Dr. Test
        Date: 12/15/2024
        
        Rx:
        1. Amoxicillin 500mg - Take twice daily for 7 days
        """
        
        results = self.analyzer.analyze_prescription(prescription_text)
        
        self.assertIn("prescription", results)
        self.assertIn("validation", results)
        self.assertIn("timestamp", results)
        
        self.assertEqual(results["prescription"]["patient_name"], "Test Patient")
        self.assertEqual(results["prescription"]["doctor_name"], "Dr. Test")
        self.assertEqual(len(results["prescription"]["medications"]), 1)
    
    def test_analyze_empty_prescription(self):
        """Test analyzing empty prescription"""
        results = self.analyzer.analyze_prescription("")
        
        self.assertIn("error", results)
    
    def test_add_drug_to_database(self):
        """Test adding drug to database"""
        drug_info = {
            "generic_name": "Test Drug",
            "max_dosage": "1000",
            "description": "Test medication"
        }
        
        self.analyzer.add_drug_to_database("test_drug", drug_info)
        
        drugs = self.analyzer.get_drug_database()
        self.assertIn("test_drug", drugs)
        self.assertEqual(drugs["test_drug"]["generic_name"], "Test Drug")

class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def setUp(self):
        self.analyzer = MedicalPrescriptionAnalyzer()
    
    def test_full_analysis_workflow(self):
        """Test complete analysis workflow"""
        prescription_text = """
        Patient: Integration Test Patient
        Doctor: Dr. Integration
        Date: 12/15/2024
        
        Rx:
        1. Amoxicillin 500mg - Take twice daily for 7 days with food
        2. Ibuprofen 200mg - Take as needed for pain, maximum 3 times daily
        
        Additional Notes: Patient has no known allergies.
        """
        
        # Add drugs to database
        self.analyzer.add_drug_to_database("amoxicillin", {
            "max_dosage": "1000",
            "description": "Antibiotic"
        })
        self.analyzer.add_drug_to_database("ibuprofen", {
            "max_dosage": "2400",
            "description": "Pain reliever"
        })
        
        # Analyze prescription
        results = self.analyzer.analyze_prescription(prescription_text)
        
        # Verify results structure
        self.assertIn("prescription", results)
        self.assertIn("validation", results)
        self.assertIn("timestamp", results)
        
        # Verify prescription data
        prescription = results["prescription"]
        self.assertEqual(prescription["patient_name"], "Integration Test Patient")
        self.assertEqual(prescription["doctor_name"], "Dr. Integration")
        self.assertEqual(len(prescription["medications"]), 2)
        
        # Verify validation results
        validation = results["validation"]
        self.assertIsInstance(validation["is_valid"], bool)
        self.assertIsInstance(validation["warnings"], list)
        self.assertIsInstance(validation["errors"], list)
        self.assertIsInstance(validation["suggestions"], list)
        self.assertIsInstance(validation["drug_interactions"], list)

def run_tests():
    """Run all tests"""
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_classes = [
        TestPrescriptionParser,
        TestDrugDatabase,
        TestPrescriptionValidator,
        TestMedicalPrescriptionAnalyzer,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    return result.wasSuccessful()

if __name__ == "__main__":
    success = run_tests()
    exit(0 if success else 1)
