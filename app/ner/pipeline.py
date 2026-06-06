import re
from typing import Dict, List
from ..utils.validators import validate_id


def _unique(items: List[str]) -> List[str]:
    seen = set()
    out = []
    for i in items:
        s = i.strip()
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    return out


def extract_entities(text: str) -> Dict[str, List[str]]:
    """Lightweight entity extraction using regex as a scaffold.

    Returns a dict with keys like PERSON, ID_NUMBER, DATE, AMOUNT.
    """
    if not text:
        return {"PERSON": [], "ID_NUMBER": [], "DATE": [], "AMOUNT": [], "ADDRESS": []}

    # PERSON: heuristic - all-caps groups of words
    persons = re.findall(r'([A-Z][A-Z ]{2,})', text)

    # ID_NUMBER: examples like FN123456, or alphanumeric with length
    ids = re.findall(r'\b([A-Z]{1,3}\d{4,10})\b', text)
    ids = [i for i in ids if validate_id(i)]

    # DATE: common formats
    dates = re.findall(r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b', text)

    # AMOUNT: numbers with optional commas and currency codes
    amounts = re.findall(r'(\b\d{1,3}(?:,\d{3})*(?:\.\d+)?\s?(?:BWP|KES|NGN|ZAR|USD)?)', text)

    return {
        "PERSON": _unique(persons),
        "ID_NUMBER": _unique(ids),
        "DATE": _unique(dates),
        "AMOUNT": _unique(amounts),
        "ADDRESS": []
    }
