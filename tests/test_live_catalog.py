"""Tests for GET /api/v1/live/catalog and home page company name coverage (issue #10)."""

from unittest.mock import patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app

EXPECTED_COMPANIES = [
    "Nexus Retail Group",
    "ClearPath Medical Systems",
    "Meridian Capital Partners",
    "SwiftRoute Solutions",
    "AgroVerde Horizonte",
]

EXPECTED_INDUSTRIES = {"retail", "healthcare", "finance", "logistics", "agribusiness"}


@pytest.mark.asyncio
async def test_catalog_returns_200_with_five_items():
    """GET /api/v1/live/catalog returns HTTP 200 and exactly 5 LiveDemoDescriptor objects."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/catalog")
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body, list)
    assert len(body) == 5


@pytest.mark.asyncio
async def test_catalog_all_items_synthetic_only():
    """Every descriptor in the catalog must have synthetic_only==True."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/catalog")
    assert resp.status_code == 200
    for item in resp.json():
        assert item["synthetic_only"] is True, f"synthetic_only is False for {item.get('industry_id')}"


@pytest.mark.asyncio
async def test_catalog_descriptor_fields_present():
    """Each catalog descriptor exposes all required LiveDemoDescriptor fields."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/catalog")
    assert resp.status_code == 200
    body = resp.json()
    required_fields = {"industry_id", "display_name", "fictional_company", "description",
                       "demo_url", "state_url", "simulate_url", "synthetic_only"}
    for item in body:
        for field in required_fields:
            assert field in item, f"Field '{field}' missing from descriptor for {item.get('industry_id')}"


@pytest.mark.asyncio
async def test_catalog_covers_all_five_industries():
    """The catalog contains entries for all 5 required industries."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/catalog")
    assert resp.status_code == 200
    industries = {item["industry_id"] for item in resp.json()}
    assert industries == EXPECTED_INDUSTRIES


@pytest.mark.asyncio
async def test_home_page_contains_all_fictional_company_names():
    """GET / renders all 5 fictional company names as clickable live demo cards."""
    with patch("app.services.firestore_client.list_demos", return_value=[]), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.get("/")
    assert resp.status_code == 200
    for company in EXPECTED_COMPANIES:
        assert company in resp.text, f"Fictional company '{company}' not found in home page HTML"
