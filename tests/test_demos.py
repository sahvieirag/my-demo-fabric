from unittest.mock import patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app

MOCK_SCENARIO = {
    "fictional_company": "Nexus Retail Group",
    "personas": [{"name": "Jamie Cole", "role": "Store Manager"}],
    "scenario_steps": ["Step 1: Analyze demand", "Step 2: Optimize inventory"],
}


@pytest.mark.asyncio
async def test_create_demo_success():
    with patch("app.services.gemini.generate_demo_scenario", return_value=MOCK_SCENARIO), \
         patch("app.services.firestore_client.save_demo"), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post("/api/v1/demos", json={"industry": "retail", "num_steps": 2})
    assert resp.status_code == 200
    body = resp.json()
    assert body["synthetic_only"] is True
    assert body["demo_id"]
    assert body["fictional_company"] == "Nexus Retail Group"
    assert len(body["scenario_steps"]) >= 1
    assert "traceback" not in str(body).lower()


@pytest.mark.asyncio
async def test_create_demo_invalid_industry():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/api/v1/demos", json={"industry": "INVALID_INDUSTRY", "num_steps": 2})
    assert resp.status_code == 422
    body = resp.json()
    # Must not expose stack trace
    assert "traceback" not in str(body).lower()
    assert "Traceback" not in str(body)


@pytest.mark.asyncio
async def test_create_demo_guardrail_fires():
    real_company_scenario = {**MOCK_SCENARIO, "fictional_company": "Google LLC"}
    with patch("app.services.gemini.generate_demo_scenario", return_value=real_company_scenario), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post("/api/v1/demos", json={"industry": "retail", "num_steps": 2})
    assert resp.status_code == 422
    body = resp.json()
    assert "traceback" not in str(body).lower()


@pytest.mark.asyncio
async def test_create_demo_gemini_unavailable():
    with patch("app.services.gemini.generate_demo_scenario", side_effect=RuntimeError("timeout")), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post("/api/v1/demos", json={"industry": "retail", "num_steps": 2})
    assert resp.status_code == 503
    body = resp.json()
    assert "traceback" not in str(body).lower()
    assert "token" not in str(body).lower()


@pytest.mark.asyncio
async def test_list_demos_empty():
    with patch("app.services.firestore_client.list_demos", return_value=[]), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.get("/api/v1/demos")
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.asyncio
async def test_get_demo_not_found():
    with patch("app.services.firestore_client.get_demo", return_value=None), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.get("/api/v1/demos/nonexistent-id")
    assert resp.status_code == 404
