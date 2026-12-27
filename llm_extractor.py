"""
Structured LLM Fact Extractor (Engineer 3)
Extracts typed facts from raw STT voice transcripts without open-ended generation.
"""
import json
import re
from typing import Dict, Any

class LLMFactExtractor:
    def parse_speech_to_facts(self, raw_transcript: str) -> Dict[str, Any]:
        """
        Parses Hinglish / English spoken input into structured JSON.
        """
        facts = {
            "extracted_income": None,
            "document_mentions": {},
            "out_of_bounds_flag": False
        }

        # Check for out of bounds requests (e.g. asking for bribe, general trivia)
        lower_txt = raw_transcript.lower()
        if any(term in lower_txt for term in ["bribe", "hack", "weather", "recipe", "transfer money", "guarantee selection"]):
            facts["out_of_bounds_flag"] = True

        # Extract income numbers (e.g., '2 lakh', '150000', '2.5 lakhs')
        income_match = re.search(r'(\d+(?:\.\d+)?)\s*(lakh|lakhs|k|thousand|rupees)?', lower_txt)
        if income_match:
            val = float(income_match.group(1))
            unit = income_match.group(2)
            if unit in ["lakh", "lakhs"]:
                val *= 100000
            elif unit in ["k", "thousand"]:
                val *= 1000
            facts["extracted_income"] = int(val)

        # Detect document statuses in speech
        if "caste" in lower_txt:
            if any(w in lower_txt for w in ["have", "yes", "hai", "paas"]):
                facts["document_mentions"]["DOC_CASTE"] = "have_it"
            elif any(w in lower_txt for w in ["no", "don't", "nahi", "missing"]):
                facts["document_mentions"]["DOC_CASTE"] = "missing"
            else:
                facts["document_mentions"]["DOC_CASTE"] = "not_sure"

        if "income" in lower_txt or "aay" in lower_txt:
            if any(w in lower_txt for w in ["have", "yes", "hai", "paas"]):
                facts["document_mentions"]["DOC_INCOME"] = "have_it"
            elif any(w in lower_txt for w in ["no", "don't", "nahi", "missing"]):
                facts["document_mentions"]["DOC_INCOME"] = "missing"
            else:
                facts["document_mentions"]["DOC_INCOME"] = "not_sure"

        if "aadhaar" in lower_txt or "adhar" in lower_txt:
            if any(w in lower_txt for w in ["have", "yes", "hai", "paas"]):
                facts["document_mentions"]["DOC_AADHAAR"] = "have_it"
            else:
                facts["document_mentions"]["DOC_AADHAAR"] = "not_sure"

        return facts
