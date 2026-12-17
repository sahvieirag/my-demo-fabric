import re

# Known real company name patterns (case-insensitive)
_REAL_COMPANY_PATTERNS = [
    r'\bGoogle\b', r'\bAlphabet\b', r'\bApple\b', r'\bAmazon\b', r'\bAWS\b',
    r'\bMicrosoft\b', r'\bAzure\b', r'\bMeta\b', r'\bFacebook\b', r'\bInstagram\b',
    r'\bTesla\b', r'\bOpenAI\b', r'\bAnthropic\b', r'\bSalesforce\b', r'\bOracle\b',
    r'\bSAP\b', r'\bIBM\b', r'\bWalmart\b', r'\bTarget\b', r'\bCostco\b',
    r'\bMcKinsey\b', r'\bDeloitte\b', r'\bAccenture\b', r'\bPwC\b', r'\bEY\b',
    r'\bJPMorgan\b', r'\bGoldman\b', r'\bCitigroup\b', r'\bBoA\b', r'\bWellsFargo\b',
]

# Known real public figure name patterns (case-insensitive, full names or unambiguous monikers)
_REAL_PERSON_PATTERNS = [
    r'\bElon\s+Musk\b', r'\bJeff\s+Bezos\b', r'\bBill\s+Gates\b', r'\bWarren\s+Buffett\b',
    r'\bMark\s+Zuckerberg\b', r'\bTim\s+Cook\b', r'\bSundar\s+Pichai\b', r'\bSatya\s+Nadella\b',
    r'\bSam\s+Altman\b', r'\bJoe\s+Biden\b', r'\bDonald\s+Trump\b', r'\bBarack\s+Obama\b',
    r'\bVladimir\s+Putin\b', r'\bXi\s+Jinping\b',
]

# PII patterns
_PII_PATTERNS = [
    r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b',  # email
    r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',                      # phone
    r'\b\d{3}-\d{2}-\d{4}\b',                                   # SSN
    r'\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14})\b',       # credit card
]

_COMPILED_COMPANY = [re.compile(p, re.IGNORECASE) for p in _REAL_COMPANY_PATTERNS]
_COMPILED_PERSON = [re.compile(p, re.IGNORECASE) for p in _REAL_PERSON_PATTERNS]
_COMPILED_PII = [re.compile(p, re.IGNORECASE) for p in _PII_PATTERNS]
_ALL_PATTERNS = _COMPILED_COMPANY + _COMPILED_PERSON + _COMPILED_PII


def is_fictional_compliant(text: str) -> bool:
    """Returns True if text contains only fictional content. False if real content detected."""
    for pattern in _ALL_PATTERNS:
        if pattern.search(text):
            return False
    return True


def check_fictional_compliance_detailed(text: str) -> dict:
    """
    Returns a dict describing the guardrail result.
    Keys: allowed (bool), reason (str), matched_category (str | None).
    Never raises; never persists anything.
    """
    for pattern in _COMPILED_COMPANY:
        if pattern.search(text):
            return {
                "allowed": False,
                "reason": "real company name detected",
                "matched_category": "real_company",
            }
    for pattern in _COMPILED_PERSON:
        if pattern.search(text):
            return {
                "allowed": False,
                "reason": "real public figure name detected",
                "matched_category": "real_person",
            }
    for pattern in _COMPILED_PII:
        if pattern.search(text):
            return {
                "allowed": False,
                "reason": "PII pattern detected",
                "matched_category": "pii",
            }
    return {
        "allowed": True,
        "reason": "text passes fictional compliance check",
        "matched_category": None,
    }


def assert_fictional_compliance(data: dict) -> None:
    """
    Raises ValueError if any part of data contains non-fictional content.
    Call before every Firestore write and before every API response.
    """
    text_repr = str(data)
    if not is_fictional_compliant(text_repr):
        raise ValueError("scenario contains non-fictional content")
