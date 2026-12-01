from unittest.mock import patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_index_loads():
    with patch("app.services.firestore_client.list_demos", return_value=[]), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.get("/")
    assert resp.status_code == 200
    assert "Demo Studio" in resp.text
    assert "industry" in resp.text.lower() or "Industry" in resp.text


@pytest.mark.asyncio
async def test_index_shows_industries():
    with patch("app.services.firestore_client.list_demos", return_value=[]), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.get("/")
    assert resp.status_code == 200
    # At least one known industry appears
    text = resp.text.lower()
    assert "retail" in text or "healthcare" in text or "finance" in text


@pytest.mark.asyncio
async def test_index_shows_saved_demos():
    mock_demos = [{
        "demo_id": "ui-test-123",
        "industry": "finance",
        "fictional_company": "Pinnacle Financial Group",
        "personas": [{"name": "Alex Mercer", "role": "Risk Analyst"}],
        "scenario_steps": ["Step 1"],
        "synthetic_only": True,
        "created_at": "2026-12-01T00:00:00Z",
    }]
    with patch("app.services.firestore_client.list_demos", return_value=mock_demos), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.get("/")
    assert resp.status_code == 200
    assert "Pinnacle Financial Group" in resp.text


@pytest.mark.asyncio
async def test_demo_detail_not_found():
    with patch("app.services.firestore_client.get_demo", return_value=None), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.get("/demos/nonexistent-id")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_demo_detail_found():
    mock_demo = {
        "demo_id": "ui-detail-456",
        "industry": "retail",
        "fictional_company": "Nexus Retail Group",
        "personas": [{"name": "Jamie Cole", "role": "Manager"}],
        "scenario_steps": ["Step 1: Analyze demand", "Step 2: Optimize inventory"],
        "synthetic_only": True,
        "created_at": "2026-12-01T00:00:00Z",
    }
    with patch("app.services.firestore_client.get_demo", return_value=mock_demo), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.get("/demos/ui-detail-456")
    assert resp.status_code == 200
    assert "Nexus Retail Group" in resp.text
    assert "Jamie Cole" in resp.text
    assert "Analyze demand" in resp.text
