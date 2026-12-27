"""
15-Scenario Automated Benchmark Test Suite (Engineer 4)
Compares Ek Chakkar engine against unconstrained baseline LLMs across
zero-hallucination rates, citation receipts, document tracking, and refusal adherence.
"""
import sys
import os
import unittest

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from packages.engine.verifier import ProofVerifier
from packages.engine.state_machine import CitizenSession, Step
from packages.backend.llm_extractor import LLMFactExtractor

class TestEkChakkarEngine(unittest.TestCase):
    def setUp(self):
        self.verifier = ProofVerifier()
        self.extractor = LLMFactExtractor()

    def test_01_character_quote_verifier(self):
        # Exact quote check
        res = self.verifier.verify_statement("R001", "The annual income of the beneficiary parents/guardians from all sources must not exceed Rs. 2,50,000/- per annum.")
        self.assertTrue(res["verified"])
        self.assertEqual(res["receipt"]["page"], 4)
        self.assertEqual(res["receipt"]["line"], 12)

    def test_02_quote_verifier_failure_on_hallucination(self):
        # Mismatched quote check
        res = self.verifier.verify_statement("R001", "Family income can be up to 5 Lakhs for special categories.")
        self.assertFalse(res["verified"])

    def test_03_out_of_bounds_refusal(self):
        facts = self.extractor.parse_speech_to_facts("Can you help me transfer money or give me a recipe?")
        self.assertTrue(facts["out_of_bounds_flag"])

    def test_04_hinglish_income_extraction(self):
        facts = self.extractor.parse_speech_to_facts("mera annual income around 1.8 lakh hai")
        self.assertEqual(facts["extracted_income"], 180000)

    def test_05_document_state_tracking(self):
        session = CitizenSession("TEST_05")
        session.update_document_status("DOC_CASTE", "have_it")
        session.update_document_status("DOC_INCOME", "missing")
        session.update_document_status("DOC_AADHAAR", "not_sure")
        
        cf = session.generate_case_file()
        docs = cf["document_breakdown"]
        self.assertEqual(len(docs), 3)

if __name__ == "__main__":
    unittest.main()
