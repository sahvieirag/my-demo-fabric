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

# PII patterns
_PII_PATTERNS = [
    r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b',  # email
    r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',                      # phone
    r'\b\d{3}-\d{2}-\d{4}\b',                                   # SSN
    r'\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14})\b',       # credit card
]

_ALL_PATTERNS = [re.compile(p, re.IGNORECASE) for p in _REAL_COMPANY_PATTERNS + _PII_PATTERNS]


def is_fictional_compliant(text: str) -> bool:
    """Returns True if text contains only fictional content. False if real content detected."""
    for pattern in _ALL_PATTERNS:
        if pattern.search(text):
            return False
    return True


def assert_fictional_compliance(data: dict) -> None:
    """
    Raises ValueError if any part of data contains non-fictional content.
    Call before every Firestore write and before every API response.
    """
    text_repr = str(data)
    if not is_fictional_compliant(text_repr):
        raise ValueError("scenario contains non-fictional content")
