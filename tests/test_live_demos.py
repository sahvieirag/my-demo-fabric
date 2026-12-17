from unittest.mock import patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_live_catalog_returns_all_five_industries():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/catalog")
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body, list)
    assert len(body) == 5
    industries = {item["industry_id"] for item in body}
    assert industries == {"retail", "healthcare", "finance", "logistics", "agribusiness"}
    for item in body:
        assert item["synthetic_only"] is True


@pytest.mark.asyncio
async def test_retail_live_state_and_simulate():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        state = await ac.get("/api/v1/live/retail/state")
        assert state.status_code == 200
        assert state.json()["fictional_company"] == "Nexus Retail Group"
        assert state.json()["synthetic_only"] is True

        sim = await ac.post(
            "/api/v1/live/retail/simulate",
            json={"sku_id": "NX-101", "demand_surge_pct": 80, "promo_discount_pct": 20, "lead_time_days": 6},
        )
        assert sim.status_code == 200
        body = sim.json()
        assert body["synthetic_only"] is True
        assert body["risk_level"] in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
        assert body["recommended_reorder_units"] >= 0

        missing = await ac.post("/api/v1/live/retail/simulate", json={"sku_id": "UNKNOWN-SKU"})
        assert missing.status_code == 404

        invalid = await ac.post("/api/v1/live/retail/simulate", json={"sku_id": "NX-101", "promo_discount_pct": 99})
        assert invalid.status_code == 422


@pytest.mark.asyncio
async def test_healthcare_live_state_and_simulate():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        state = await ac.get("/api/v1/live/healthcare/state")
        assert state.status_code == 200
        assert state.json()["fictional_company"] == "ClearPath Medical Systems"

        sim = await ac.post(
            "/api/v1/live/healthcare/simulate",
            json={"incoming_urgent_cases": 4, "available_rooms": 6, "triage_strategy": "severity_first"},
        )
        assert sim.status_code == 200
        body = sim.json()
        assert body["synthetic_only"] is True
        assert len(body["optimized_queue"]) >= 9

        invalid = await ac.post(
            "/api/v1/live/healthcare/simulate",
            json={"triage_strategy": "invalid_mode"},
        )
        assert invalid.status_code == 422


@pytest.mark.asyncio
async def test_finance_live_state_and_simulate():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        state = await ac.get("/api/v1/live/finance/state")
        assert state.status_code == 200
        assert state.json()["fictional_company"] == "Meridian Capital Partners"

        high_risk = await ac.post(
            "/api/v1/live/finance/simulate",
            json={
                "transaction_amount_usd": 45000.0,
                "velocity_per_hour": 14,
                "cross_border": True,
                "risk_profile": "conservative",
            },
        )
        assert high_risk.status_code == 200
        assert high_risk.json()["decision"] == "BLOCK"
        assert high_risk.json()["synthetic_only"] is True

        low_risk = await ac.post(
            "/api/v1/live/finance/simulate",
            json={
                "transaction_amount_usd": 400.0,
                "velocity_per_hour": 1,
                "cross_border": False,
                "risk_profile": "growth",
            },
        )
        assert low_risk.status_code == 200
        assert low_risk.json()["decision"] == "APPROVE"

        invalid = await ac.post("/api/v1/live/finance/simulate", json={"transaction_amount_usd": -10})
        assert invalid.status_code == 422


@pytest.mark.asyncio
async def test_logistics_live_state_and_simulate():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        state = await ac.get("/api/v1/live/logistics/state")
        assert state.status_code == 200
        assert state.json()["fictional_company"] == "SwiftRoute Solutions"

        sim = await ac.post(
            "/api/v1/live/logistics/simulate",
            json={"weather_severity": "storm", "traffic_delay_min": 35, "active_vehicles": 10, "priority_stops": 16},
        )
        assert sim.status_code == 200
        body = sim.json()
        assert body["synthetic_only"] is True
        assert len(body["rerouted_plan"]) == 4

        invalid = await ac.post("/api/v1/live/logistics/simulate", json={"weather_severity": "tornado"})
        assert invalid.status_code == 422


@pytest.mark.asyncio
async def test_agribusiness_live_state_and_simulate():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        state = await ac.get("/api/v1/live/agribusiness/state")
        assert state.status_code == 200
        assert state.json()["fictional_company"] == "AgroVerde Horizonte"

        sim = await ac.post(
            "/api/v1/live/agribusiness/simulate",
            json={"plot_id": "TALHAO-A1", "rainfall_mm": 12.0, "soil_moisture_pct": 28.0, "temperature_c": 35.0},
        )
        assert sim.status_code == 200
        body = sim.json()
        assert body["synthetic_only"] is True
        assert body["water_stress_index"] in {"OPTIMAL", "WATCH", "STRESS", "CRITICAL"}
        assert body["recommended_irrigation_mm"] >= 0

        missing = await ac.post("/api/v1/live/agribusiness/simulate", json={"plot_id": "UNKNOWN"})
        assert missing.status_code == 404

        invalid = await ac.post("/api/v1/live/agribusiness/simulate", json={"plot_id": "TALHAO-A1", "soil_moisture_pct": 250})
        assert invalid.status_code == 422


@pytest.mark.asyncio
async def test_live_simulation_guardrail_fail_closed():
    with patch(
        "app.services.gemini.generate_live_insight",
        return_value=("Partner with Microsoft immediately.", "vertex_ai:test"),
    ):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post("/api/v1/live/retail/simulate", json={"sku_id": "NX-101"})
    assert resp.status_code == 422
    assert "traceback" not in resp.text.lower()


@pytest.mark.asyncio
async def test_live_demo_ui_routes():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        for industry in ["retail", "healthcare", "finance", "logistics", "agribusiness"]:
            resp = await ac.get(f"/demos/live/{industry}")
            assert resp.status_code == 200
            assert "Synthetic Live Workbench" in resp.text

        not_found = await ac.get("/demos/live/unknown-industry")
        assert not_found.status_code == 404
