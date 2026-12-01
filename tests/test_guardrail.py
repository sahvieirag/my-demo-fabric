import pytest

from app.services.guardrail import assert_fictional_compliance, is_fictional_compliant


def test_fictional_text_passes():
    assert is_fictional_compliant("Nexus Retail Group employs Jamie Cole") is True


def test_real_company_google_blocked():
    assert is_fictional_compliant("Google is our partner") is False


def test_real_company_microsoft_blocked():
    assert is_fictional_compliant("Microsoft Azure powers our platform") is False


def test_pii_email_blocked():
    assert is_fictional_compliant("Contact user@example.com for details") is False


def test_pii_ssn_blocked():
    assert is_fictional_compliant("SSN: 123-45-6789") is False


def test_assert_fictional_raises_on_real():
    with pytest.raises(ValueError, match="non-fictional"):
        assert_fictional_compliance({"company": "Microsoft", "step": "login"})


def test_assert_fictional_passes_on_synthetic():
    # Must not raise
    assert_fictional_compliance({
        "company": "Nexus Corp",
        "step": "Analyze synthetic sales data",
        "persona": "Jamie Rivera, Operations Lead",
    })
