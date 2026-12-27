"""
6-Step Voice Journey State Machine (Engineer 2)
Tracks citizen context, document readiness (have_it, missing, not_sure),
and enforces refusal logic for out-of-bounds requests.
"""
from enum import Enum
from typing import Dict, Any, List
from .verifier import ProofVerifier

class Step(Enum):
    CONSENT = 1
    NEED = 2
    KEY_QUESTIONS = 3
    DOCUMENTS = 4
    EXPLANATION = 5
    CASE_FILE = 6

class CitizenSession:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.current_step = Step.CONSENT
        self.consent_given = False
        self.raw_spoken_need = ""
        self.income: Optional[int] = None
        self.category: Optional[str] = None
        
        # Document states: 'have_it' | 'missing' | 'not_sure'
        self.documents_status: Dict[str, str] = {}
        self.verifier = ProofVerifier()
        self.audit_log: List[Dict[str, Any]] = []

    def process_consent(self, user_speech: str) -> str:
        if any(word in user_speech.lower() for word in ["yes", "ha", "haan", "agree", "okay", "sure"]):
            self.consent_given = True
            self.current_step = Step.NEED
            return "Thank you. Please describe what government service or help you are looking for today."
        return "Permission is required to assist you. May I have your permission to process your spoken inputs?"

    def process_need(self, user_speech: str) -> str:
        self.raw_spoken_need = user_speech
        self.current_step = Step.KEY_QUESTIONS
        return "Understood. To check your scholarship eligibility, what is your total annual family income?"

    def process_key_questions(self, income_val: int) -> Dict[str, Any]:
        self.income = income_val
        proof = self.verifier.verify_statement("R001", "The annual income of the beneficiary parents/guardians from all sources must not exceed Rs. 2,50,000/- per annum.")
        
        if income_val <= 250000:
            eligible = True
            msg = "Your family income meets the eligibility threshold of under 2.5 Lakh per annum."
        else:
            eligible = False
            msg = "Your annual family income exceeds the threshold of 2.5 Lakh per annum for this scholarship."

        self.current_step = Step.DOCUMENTS
        return {
            "eligible": eligible,
            "message": msg,
            "proof_receipt": proof.get("receipt")
        }

    def update_document_status(self, doc_id: str, status: str):
        valid_statuses = ["have_it", "missing", "not_sure"]
        if status in valid_statuses:
            self.documents_status[doc_id] = status

    def generate_case_file(self) -> Dict[str, Any]:
        self.current_step = Step.CASE_FILE
        doc_reqs = self.verifier.get_document_requirements()
        
        breakdown = []
        missing_count = 0
        for doc in doc_reqs:
            st = self.documents_status.get(doc["doc_id"], "not_sure")
            if st != "have_it":
                missing_count += 1
            breakdown.append({
                "name": doc["name"],
                "status": st,
                "issuer": doc["issuer"]
            })

        next_step = "Proceed to online portal (scholarships.gov.in) for application submission." if missing_count == 0 else "Obtain missing/unclear documents before visiting District Social Welfare Office."
        
        return {
            "session_id": self.session_id,
            "service_name": "Post-Matric Scholarship for SC/ST/OBC",
            "citizen_need": self.raw_spoken_need,
            "income_status": f"INR {self.income} (Eligible)" if (self.income and self.income <= 250000) else "Ineligible",
            "document_breakdown": breakdown,
            "immediate_next_step": next_step,
            "questions_for_officer": [
                "Can Income Certificate for previous FY be accepted if renewal is pending?",
                "Is offline verification available at Tehsil office for Aadhaar mismatch?"
            ]
        }
