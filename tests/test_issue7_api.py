"""
Tests for issue #7 deliverables:
  - GET /api/v1/industries: agribusiness industry present with fictional_company
  - POST /api/v1/guardrail/test: deterministic guardrail test endpoint

[REQ-002, REQ-003]
"""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_industries_includes_agribusiness():
    """agribusiness appears in GET /api/v1/industries with correct fictional_company."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/industries")
    assert resp.status_code == 200
    body = resp.json()
    ids = {item["id"] for item in body}
    assert "agribusiness" in ids
    agri = next(item for item in body if item["id"] == "agribusiness")
    assert agri["fictional_company"] == "AgroVerde Horizonte"


@pytest.mark.asyncio
async def test_guardrail_test_real_company_blocked():
    """'Google' is a real company — allowed must be false with non-null matched_category."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/api/v1/guardrail/test", json={"text": "Google"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["allowed"] is False
    assert body["matched_category"] is not None


@pytest.mark.asyncio
async def test_guardrail_test_real_person_blocked():
    """'Elon Musk' is a real public figure — allowed must be false."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/api/v1/guardrail/test", json={"text": "Elon Musk is the CEO"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["allowed"] is False
    assert body["matched_category"] is not None


@pytest.mark.asyncio
async def test_guardrail_test_pii_ssn_blocked():
    """SSN pattern must be blocked."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/api/v1/guardrail/test", json={"text": "ssn: 123-45-6789"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["allowed"] is False
    assert body["matched_category"] == "pii"


@pytest.mark.asyncio
async def test_guardrail_test_fictional_text_allowed():
    """Entirely fictional synthetic text must pass the guardrail."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post(
            "/api/v1/guardrail/test",
            json={"text": "AgroVerde Horizonte cooperative Q4 harvest telemetry"},
        )
    assert resp.status_code == 200
    body = resp.json()
    assert body["allowed"] is True
    assert body["matched_category"] is None


@pytest.mark.asyncio
async def test_guardrail_test_missing_text_returns_422():
    """Missing required 'text' field must return HTTP 422 (Pydantic validation)."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/api/v1/guardrail/test", json={})
    assert resp.status_code == 422
    body = resp.json()
    # Must not expose stack trace
    assert "traceback" not in str(body).lower()
    assert "Traceback" not in str(body)
