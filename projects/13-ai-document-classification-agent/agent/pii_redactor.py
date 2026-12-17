import re
from typing import Tuple, List

PII_RULES = [
    ("IBAN", re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b"), "[REDACTED_IBAN]"),
    ("EMAIL", re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"), "[REDACTED_EMAIL]"),
    ("DE_PHONE", re.compile(r"(?:\+49|0049|0)\s*\d{2,5}[\s/-]?\d{5,9}"), "[REDACTED_PHONE]"),
    ("DE_VAT_ID", re.compile(r"\bDE\d{9}\b"), "[REDACTED_VAT_ID]"),
]

def redact_pii(text: str) -> Tuple[str, List[str]]:
    cleaned = text
    redacted_types: List[str] = []
    for label, pattern, token in PII_RULES:
        if pattern.search(cleaned):
            cleaned = pattern.sub(token, cleaned)
            redacted_types.append(label)
    return cleaned, redacted_types
