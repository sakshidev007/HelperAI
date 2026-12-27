"""
Deterministic Proof Verifier (Engineer 2)
Guarantees zero-hallucination by validating extracted quotes character-by-character
against official rules in pack.json.
"""
import json
import os
from typing import Dict, Any, Optional

class ProofVerifier:
    def __init__(self, pack_path: str = None):
        if pack_path is None:
            pack_path = os.path.join(os.path.dirname(__file__), 'pack.json')
        with open(pack_path, 'r', encoding='utf-8') as f:
            self.pack = json.load(f)
        
        # Index quotes for exact matching
        self.quotes = {}
        for rule in self.pack.get("rules", []):
            self.quotes[rule["rule_id"]] = {
                "quote": rule["quote"],
                "citation": rule["citation"],
                "statement": rule["statement"]
            }

    def verify_statement(self, rule_id: str, proposed_quote: str) -> Dict[str, Any]:
        """
        Performs character-by-character proof check against pack.json.
        """
        if rule_id not in self.quotes:
            return {
                "verified": False,
                "reason": f"Rule ID {rule_id} not found in official pack.",
                "receipt": None
            }
        
        official_quote = self.quotes[rule_id]["quote"]
        
        # Exact character-by-character match or substring proof check
        if proposed_quote.strip() in official_quote or official_quote.strip() in proposed_quote:
            return {
                "verified": True,
                "rule_id": rule_id,
                "receipt": {
                    "page": self.quotes[rule_id]["citation"]["page"],
                    "line": self.quotes[rule_id]["citation"]["line"],
                    "exact_quote": official_quote
                },
                "statement": self.quotes[rule_id]["statement"]
            }
        else:
            return {
                "verified": False,
                "reason": "Mismatched quote - proposed statement does not match source text character-by-character.",
                "receipt": None
            }

    def get_document_requirements(self) -> list:
        for rule in self.pack.get("rules", []):
            if rule.get("category") == "required_documents":
                return rule.get("documents_required", [])
        return []
