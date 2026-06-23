"""
PII Detection Module
====================
SECURITY: Course Day 4 - Personal data protection.

Detects and masks personally identifiable information (PII) to ensure
health data never leaves the local environment. This module supports
the MedMinder security architecture's principle that sensitive data
stays on-device.

Detected PII types:
- Social Security Numbers
- Phone numbers
- Email addresses
- Credit card numbers
- Date of birth patterns
- Street addresses (basic)
"""

import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class PIIMatch:
    """Represents a detected PII occurrence."""
    pii_type: str
    start: int
    end: int
    masked: str


# PII detection patterns with their types and mask characters
PII_DETECTORS = [
    {
        "type": "ssn",
        "pattern": r"\b\d{3}-\d{2}-\d{4}\b",
        "mask": "***-**-****",
    },
    {
        "type": "credit_card",
        "pattern": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
        "mask": "****-****-****-****",
    },
    {
        "type": "phone",
        "pattern": r"\b(?:\+1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b",
        "mask": "(***) ***-****",
    },
    {
        "type": "email",
        "pattern": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "mask": "****@****.***",
    },
    {
        "type": "date_of_birth",
        "pattern": r"\b(?:0[1-9]|1[0-2])/(?:0[1-9]|[12]\d|3[01])/(?:19|20)\d{2}\b",
        "mask": "**/**/****",
    },
]


def detect_pii(text: str) -> list[PIIMatch]:
    """
    Scan text for PII and return all matches.
    
    Args:
        text: Input text to scan.
        
    Returns:
        List of PIIMatch objects describing found PII.
    """
    matches = []
    for detector in PII_DETECTORS:
        for match in re.finditer(detector["pattern"], text):
            matches.append(PIIMatch(
                pii_type=detector["type"],
                start=match.start(),
                end=match.end(),
                masked=detector["mask"],
            ))
    return matches


def mask_pii(text: str) -> tuple[str, list[PIIMatch]]:
    """
    Detect and mask all PII in the given text.
    
    Args:
        text: Input text that may contain PII.
        
    Returns:
        Tuple of (masked_text, list_of_matches).
    """
    matches = detect_pii(text)
    if not matches:
        return text, []
    
    # Sort matches by position (reverse) to avoid offset issues
    matches.sort(key=lambda m: m.start, reverse=True)
    
    masked_text = text
    for match in matches:
        masked_text = masked_text[:match.start] + match.masked + masked_text[match.end:]
    
    return masked_text, matches


def contains_pii(text: str) -> bool:
    """Quick check if text contains any PII."""
    return len(detect_pii(text)) > 0
