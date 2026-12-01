from unittest.mock import patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app

MOCK_DEMO = {
    "demo_id": "export-test-123",
    "industry": "finance",
    "fictional_company": "Pinnacle Financial Group",
    "personas": [{"name": "Alex Mercer", "role": "Risk Analyst"}],
    "scenario_steps": ["Step 1: Assess portfolio risk", "Step 2: Generate synthetic report"],
    "synthetic_only": True,
    "created_at": "2026-12-01T00:00:00Z",
}


@pytest.mark.asyncio
async def test_export_success():
    with patch("app.services.firestore_client.get_demo", return_value=MOCK_DEMO), \
         patch("app.services.firestore_client._get_client"), \
         patch("app.services.gcs_client.write_export",
               return_value="gs://test-bucket/exports/export-test-123/"), \
         patch("app.services.gcs_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post("/api/v1/demos/export-test-123/export")
    assert resp.status_code == 200
    body = resp.json()
    assert body["demo_id"] == "export-test-123"
    assert body["synthetic_only"] is True
    assert "files" in body
    assert len(body["files"]) == 2
    assert "scenario.json" in body["files"]
    assert "scenario.md" in body["files"]
    assert "export_path" in body


@pytest.mark.asyncio
async def test_export_not_found():
    with patch("app.services.firestore_client.get_demo", return_value=None), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post("/api/v1/demos/nonexistent-id/export")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_export_guardrail_fires():
    real_company_demo = {**MOCK_DEMO, "fictional_company": "Google LLC"}
    # GCS write should NOT be called when guardrail fires
    with patch("app.services.firestore_client.get_demo", return_value=real_company_demo), \
         patch("app.services.firestore_client._get_client"), \
         patch("app.services.gcs_client._get_client"), \
         patch("app.services.gcs_client.write_export") as mock_gcs:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post("/api/v1/demos/export-test-123/export")
    assert resp.status_code == 422
    mock_gcs.assert_not_called()
    body = resp.json()
    assert "traceback" not in str(body).lower()


@pytest.mark.asyncio
async def test_export_gcs_failure():
    with patch("app.services.firestore_client.get_demo", return_value=MOCK_DEMO), \
         patch("app.services.firestore_client._get_client"), \
         patch("app.services.gcs_client.write_export",
               side_effect=RuntimeError("bucket not found")), \
         patch("app.services.gcs_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post("/api/v1/demos/export-test-123/export")
    assert resp.status_code == 503
    body = resp.json()
    assert "traceback" not in str(body).lower()
    assert "bucket not found" not in str(body)


@pytest.mark.asyncio
async def test_export_no_stack_trace_on_firestore_failure():
    with patch("app.services.firestore_client.get_demo",
               side_effect=Exception("connection refused")), \
         patch("app.services.firestore_client._get_client"):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post("/api/v1/demos/some-id/export")
    assert resp.status_code == 503
    body = resp.json()
    assert "traceback" not in str(body).lower()
    assert "connection refused" not in str(body)
