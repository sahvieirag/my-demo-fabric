"""
Expanded live-demo test suite — ≥ 50 parametrised + standalone tests.
"""
from unittest.mock import patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app

INDUSTRIES = [
    ("retail", "Nexus Retail Group"),
    ("healthcare", "ClearPath Medical Systems"),
    ("finance", "Meridian Capital Partners"),
    ("logistics", "SwiftRoute Solutions"),
    ("agribusiness", "AgroVerde Horizonte"),
]

# ---------------------------------------------------------------------------
# Parametrised: 4 × 5 = 20 tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize("industry,company", INDUSTRIES)
async def test_demo_page_200(industry: str, company: str) -> None:
    """GET /demos/live/<industry> returns 200 and renders the workbench."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get(f"/demos/live/{industry}")
    assert resp.status_code == 200
    assert "Synthetic Live Workbench" in resp.text


@pytest.mark.asyncio
@pytest.mark.parametrize("industry,company", INDUSTRIES)
async def test_state_200_synthetic_only(industry: str, company: str) -> None:
    """GET /api/v1/live/<industry>/state returns 200, synthetic_only==True, correct company."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get(f"/api/v1/live/{industry}/state")
    assert resp.status_code == 200
    body = resp.json()
    assert body["synthetic_only"] is True, f"{industry}: expected synthetic_only==True"
    assert body["fictional_company"] == company, f"{industry}: expected company {company!r}"


@pytest.mark.asyncio
@pytest.mark.parametrize("industry,company", INDUSTRIES)
async def test_simulate_fallback_200(industry: str, company: str) -> None:
    """POST simulate with mocked Gemini exception → fallback 200, synthetic_only, non-empty steps."""
    _scenario = {
        "retail": "demand_spike",
        "healthcare": "surge_response",
        "finance": "fraud_detection",
        "logistics": "route_reoptimize",
        "agribusiness": "irrigation_optimize",
    }[industry]
    with patch(
        "app.services.gemini.generate_live_insight",
        side_effect=RuntimeError("Gemini unavailable"),
    ):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post(
                f"/api/v1/live/{industry}/simulate",
                json={"scenario": _scenario},
            )
    assert resp.status_code == 200, f"{industry}: expected 200, got {resp.status_code}"
    body = resp.json()
    assert body["synthetic_only"] is True
    assert isinstance(body["scenario_steps"], list)
    assert len(body["scenario_steps"]) > 0, f"{industry}: scenario_steps must not be empty"
    assert body["fictional_company"] == company


@pytest.mark.asyncio
@pytest.mark.parametrize("industry,company", INDUSTRIES)
async def test_simulate_missing_scenario_422(industry: str, company: str) -> None:
    """POST simulate with no scenario field → 422 Pydantic validation error."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post(f"/api/v1/live/{industry}/simulate", json={})
    assert resp.status_code == 422, f"{industry}: expected 422 for missing scenario"


# ---------------------------------------------------------------------------
# Parametrised: state endpoint returns all required typed fields (5 tests)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize("industry,company", INDUSTRIES)
async def test_state_has_typed_fields(industry: str, company: str) -> None:
    """State endpoint returns typed summary fields specific to the industry."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get(f"/api/v1/live/{industry}/state")
    assert resp.status_code == 200
    body = resp.json()
    assert "synthetic_personas" in body, f"{industry}: missing synthetic_personas"
    assert len(body["synthetic_personas"]) >= 2
    if industry == "retail":
        assert body["store_count"] == 142
        assert body["sku_count"] == 48500
    elif industry == "healthcare":
        assert body["active_patients"] == 312
        assert body["beds_available"] == 47
    elif industry == "finance":
        assert body["portfolio_value_m"] == 2340.5
        assert body["active_positions"] == 87
    elif industry == "logistics":
        assert body["vehicles_in_fleet"] == 203
        assert body["on_time_rate"] == 0.94
    elif industry == "agribusiness":
        assert body["monitored_hectares"] == 18400
        assert body["active_sensors"] == 2310


# ---------------------------------------------------------------------------
# Parametrised: simulate returns ScenarioSimulateResponse shape (5 tests)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize("industry,company", INDUSTRIES)
async def test_simulate_response_shape(industry: str, company: str) -> None:
    """Simulate returns ScenarioSimulateResponse with all required fields."""
    _scenarios = {
        "retail": "overstock_clearance",
        "healthcare": "discharge_optimization",
        "finance": "stress_test",
        "logistics": "delay_mitigation",
        "agribusiness": "pest_risk_scan",
    }
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post(
            f"/api/v1/live/{industry}/simulate",
            json={"scenario": _scenarios[industry]},
        )
    assert resp.status_code == 200
    body = resp.json()
    for field in ("industry_id", "scenario", "result_summary", "scenario_steps",
                  "synthetic_only", "fictional_company"):
        assert field in body, f"{industry}: missing field {field!r}"
    assert body["industry_id"] == industry
    assert body["fictional_company"] == company
    assert body["synthetic_only"] is True
    assert isinstance(body["scenario_steps"], list)
    assert len(body["scenario_steps"]) > 0


# ---------------------------------------------------------------------------
# Standalone tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_live_catalog_returns_all_five_industries() -> None:
    """GET /api/v1/live/catalog returns flat array with all 5 industry entries."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/catalog")
    assert resp.status_code == 200
    body = resp.json()
    # catalog returns a flat list[LiveDemoDescriptor]
    assert isinstance(body, list)
    assert len(body) == 5
    industries = {item["industry_id"] for item in body}
    assert industries == {"retail", "healthcare", "finance", "logistics", "agribusiness"}


@pytest.mark.asyncio
async def test_live_catalog_all_items_synthetic_only() -> None:
    """Every catalog item has synthetic_only==True."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/catalog")
    body = resp.json()
    for item in body:
        assert item["synthetic_only"] is True


@pytest.mark.asyncio
async def test_guardrail_blocks_real_entity_in_simulate() -> None:
    """Gemini returns real company name 'Microsoft' → guardrail fires → 422, no traceback."""
    with patch(
        "app.services.gemini.generate_live_insight",
        return_value=("Partner with Microsoft immediately.", "vertex_ai:test"),
    ):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post(
                "/api/v1/live/retail/simulate",
                json={"scenario": "demand_spike"},
            )
    assert resp.status_code == 422
    assert "traceback" not in resp.text.lower()


@pytest.mark.asyncio
async def test_demo_page_unknown_industry_404() -> None:
    """GET /demos/live/unknown → 404."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/demos/live/unknown")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_simulate_unknown_industry_404() -> None:
    """POST /api/v1/live/unknown/simulate → 404 (route does not exist)."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/api/v1/live/unknown/simulate", json={"scenario": "test"})
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_state_unknown_industry_404() -> None:
    """GET /api/v1/live/unknown/state → 404 (route does not exist)."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/unknown/state")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_simulate_response_has_scenario_steps_list() -> None:
    """Simulate endpoint scenario_steps is a non-empty list of strings."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post(
            "/api/v1/live/finance/simulate",
            json={"scenario": "portfolio_rebalance"},
        )
    assert resp.status_code == 200
    body = resp.json()
    steps = body["scenario_steps"]
    assert isinstance(steps, list)
    assert len(steps) > 0
    assert all(isinstance(s, str) for s in steps)


@pytest.mark.asyncio
async def test_simulate_all_retail_scenarios() -> None:
    """All 3 retail scenarios return 200 with correct shape."""
    for scenario in ["demand_spike", "seasonal_restock", "overstock_clearance"]:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post(
                "/api/v1/live/retail/simulate",
                json={"scenario": scenario},
            )
        assert resp.status_code == 200, f"retail/{scenario} failed"
        assert resp.json()["scenario"] == scenario


@pytest.mark.asyncio
async def test_simulate_all_healthcare_scenarios() -> None:
    """All 3 healthcare scenarios return 200."""
    for scenario in ["surge_response", "elective_scheduling", "discharge_optimization"]:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post(
                "/api/v1/live/healthcare/simulate",
                json={"scenario": scenario},
            )
        assert resp.status_code == 200, f"healthcare/{scenario} failed"
        assert resp.json()["scenario"] == scenario


@pytest.mark.asyncio
async def test_simulate_all_finance_scenarios() -> None:
    """All 3 finance scenarios return 200."""
    for scenario in ["fraud_detection", "portfolio_rebalance", "stress_test"]:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post(
                "/api/v1/live/finance/simulate",
                json={"scenario": scenario},
            )
        assert resp.status_code == 200, f"finance/{scenario} failed"
        assert resp.json()["scenario"] == scenario


@pytest.mark.asyncio
async def test_simulate_all_logistics_scenarios() -> None:
    """All 3 logistics scenarios return 200."""
    for scenario in ["route_reoptimize", "fleet_surge", "delay_mitigation"]:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post(
                "/api/v1/live/logistics/simulate",
                json={"scenario": scenario},
            )
        assert resp.status_code == 200, f"logistics/{scenario} failed"
        assert resp.json()["scenario"] == scenario


@pytest.mark.asyncio
async def test_simulate_all_agribusiness_scenarios() -> None:
    """All 3 agribusiness scenarios return 200."""
    for scenario in ["irrigation_optimize", "harvest_forecast", "pest_risk_scan"]:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post(
                "/api/v1/live/agribusiness/simulate",
                json={"scenario": scenario},
            )
        assert resp.status_code == 200, f"agribusiness/{scenario} failed"
        assert resp.json()["scenario"] == scenario


@pytest.mark.asyncio
async def test_live_demo_ui_routes_200_all_industries() -> None:
    """All 5 industry demo pages return 200 and contain workbench text."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        for industry in ["retail", "healthcare", "finance", "logistics", "agribusiness"]:
            resp = await ac.get(f"/demos/live/{industry}")
            assert resp.status_code == 200
            assert "Synthetic Live Workbench" in resp.text


@pytest.mark.asyncio
async def test_simulate_parameters_field_is_optional() -> None:
    """ScenarioSimulateRequest.parameters is optional — omitting it still returns 200."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post(
            "/api/v1/live/logistics/simulate",
            json={"scenario": "fleet_surge"},
        )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_simulate_parameters_field_accepts_dict() -> None:
    """ScenarioSimulateRequest.parameters accepts an arbitrary dict."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post(
            "/api/v1/live/agribusiness/simulate",
            json={"scenario": "harvest_forecast", "parameters": {"custom_key": 42}},
        )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_state_retail_seed_values() -> None:
    """RetailLiveState has correct seed values for key fields."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/retail/state")
    body = resp.json()
    assert body["store_count"] == 142
    assert body["sku_count"] == 48500
    assert body["low_stock_alerts"] == 23
    assert body["top_demand_category"] == "Home & Garden"
    assert body["demand_forecast_accuracy"] == 0.91


@pytest.mark.asyncio
async def test_state_finance_seed_values() -> None:
    """FinanceLiveState has correct seed values."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/finance/state")
    body = resp.json()
    assert body["portfolio_value_m"] == 2340.5
    assert body["active_positions"] == 87
    assert body["fraud_alerts_today"] == 3
    assert body["top_sector"] == "Synthetic Tech Index"
    assert body["risk_score"] == 0.23


@pytest.mark.asyncio
async def test_state_agribusiness_seed_values() -> None:
    """AgribusinessLiveState has correct seed values."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/agribusiness/state")
    body = resp.json()
    assert body["monitored_hectares"] == 18400
    assert body["active_sensors"] == 2310
    assert body["harvest_forecast_tons"] == 8740
    assert body["crop_stress_alerts"] == 7
    assert body["soil_moisture_avg"] == 0.42


@pytest.mark.asyncio
async def test_state_healthcare_seed_values() -> None:
    """HealthcareLiveState has correct seed values."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/healthcare/state")
    body = resp.json()
    assert body["active_patients"] == 312
    assert body["beds_available"] == 47
    assert body["avg_wait_minutes"] == 34
    assert body["scheduled_today"] == 189
    assert body["critical_alerts"] == 2


@pytest.mark.asyncio
async def test_state_logistics_seed_values() -> None:
    """LogisticsLiveState has correct seed values."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/logistics/state")
    body = resp.json()
    assert body["active_routes"] == 58
    assert body["vehicles_in_fleet"] == 203
    assert body["on_time_rate"] == 0.94
    assert body["delayed_shipments"] == 11
    assert body["avg_route_minutes"] == 47


@pytest.mark.asyncio
async def test_simulate_industry_id_matches_industry() -> None:
    """ScenarioSimulateResponse.industry_id matches the requested industry."""
    for industry, _ in INDUSTRIES:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            resp = await ac.post(
                f"/api/v1/live/{industry}/simulate",
                json={"scenario": "demand_spike"},
            )
        assert resp.status_code == 200
        assert resp.json()["industry_id"] == industry


@pytest.mark.asyncio
async def test_catalog_items_have_all_required_fields() -> None:
    """Every catalog item contains all required LiveDemoDescriptor fields."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/live/catalog")
    body = resp.json()
    required = {
        "industry_id", "display_name", "fictional_company", "description",
        "demo_url", "state_url", "simulate_url", "synthetic_only",
    }
    for item in body:
        missing = required - set(item.keys())
        assert not missing, f"Catalog item {item['industry_id']} missing fields: {missing}"


@pytest.mark.asyncio
async def test_scenario_dropdown_present_in_demo_page() -> None:
    """The scenario select dropdown is rendered in every industry demo page."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        for industry in ["retail", "healthcare", "finance", "logistics", "agribusiness"]:
            resp = await ac.get(f"/demos/live/{industry}")
            assert resp.status_code == 200
            assert 'id="scenario"' in resp.text, f"{industry}: missing scenario dropdown"


@pytest.mark.asyncio
async def test_simulate_unknown_scenario_still_returns_200() -> None:
    """An unknown scenario name falls back to generic steps and returns 200."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post(
            "/api/v1/live/retail/simulate",
            json={"scenario": "totally_unknown_scenario_xyz"},
        )
    assert resp.status_code == 200
    body = resp.json()
    assert body["synthetic_only"] is True
    assert len(body["scenario_steps"]) > 0
