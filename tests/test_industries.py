import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_industries_returns_list():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/industries")
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body, list)
    assert len(body) >= 4
    for item in body:
        assert "id" in item
        assert "name" in item
        assert "description" in item


@pytest.mark.asyncio
async def test_industries_has_required_ids():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/industries")
    ids = [i["id"] for i in resp.json()]
    for required in ["retail", "healthcare", "finance", "logistics"]:
        assert required in ids
