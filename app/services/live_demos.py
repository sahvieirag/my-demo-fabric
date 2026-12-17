from app.models.live_demos import (
    AgribusinessSimulateRequest,
    AgribusinessSimulateResponse,
    AgribusinessStateResponse,
    ClinicQueueItem,
    DeliveryRoute,
    FarmPlot,
    FinanceSimulateRequest,
    FinanceSimulateResponse,
    FinanceStateResponse,
    HealthcareSimulateRequest,
    HealthcareSimulateResponse,
    HealthcareStateResponse,
    LiveDemoCatalogItem,
    LiveDemoCatalogResponse,
    LogisticsSimulateRequest,
    LogisticsSimulateResponse,
    LogisticsStateResponse,
    PortfolioSlice,
    RetailSimulateRequest,
    RetailSimulateResponse,
    RetailSku,
    RetailStateResponse,
    SyntheticTransaction,
)
from app.services import gemini, guardrail


def _enforce_guardrail(payload: dict) -> dict:
    guardrail.assert_fictional_compliance(payload)
    return payload


CATALOG_ITEMS: list[LiveDemoCatalogItem] = [
    LiveDemoCatalogItem(
        industry="retail",
        title="Demand Forecasting & Smart Inventory",
        fictional_company="Nexus Retail Group",
        headline="Simulate promotional surges, detect stockout risks, and compute optimal reorders.",
        capabilities=["SKU Inventory Monitor", "Promo Surge Simulator", "Reorder Recommendations"],
        live_url="/demos/live/retail",
        state_endpoint="/api/v1/live/retail/state",
        simulate_endpoint="/api/v1/live/retail/simulate",
    ),
    LiveDemoCatalogItem(
        industry="healthcare",
        title="Patient Flow & Smart Scheduling",
        fictional_company="ClearPath Medical Systems",
        headline="Balance urgent triage arrivals, clinic room allocation, and patient wait-time KPIs.",
        capabilities=["Triage Queue Optimizer", "Room Utilization Simulator", "Wait-Time Forecasting"],
        live_url="/demos/live/healthcare",
        state_endpoint="/api/v1/live/healthcare/state",
        simulate_endpoint="/api/v1/live/healthcare/simulate",
    ),
    LiveDemoCatalogItem(
        industry="finance",
        title="Fraud Detection & Portfolio Risk",
        fictional_company="Meridian Capital Partners",
        headline="Score synthetic transactions with explainable risk signals and rebalance portfolios.",
        capabilities=["Real-Time Fraud Scoring", "Explainable Risk Signals", "Portfolio Rebalancing"],
        live_url="/demos/live/finance",
        state_endpoint="/api/v1/live/finance/state",
        simulate_endpoint="/api/v1/live/finance/simulate",
    ),
    LiveDemoCatalogItem(
        industry="logistics",
        title="Last-Mile Route & Fleet Optimizer",
        fictional_company="SwiftRoute Solutions",
        headline="Simulate weather and traffic disruptions to recalculate ETAs and protect fleet SLA.",
        capabilities=["Fleet Dispatch Console", "Disruption Rerouting", "SLA & Distance Analytics"],
        live_url="/demos/live/logistics",
        state_endpoint="/api/v1/live/logistics/state",
        simulate_endpoint="/api/v1/live/logistics/simulate",
    ),
    LiveDemoCatalogItem(
        industry="agribusiness",
        title="Crop Telemetry & Harvest Forecast",
        fictional_company="AgroVerde Horizonte",
        headline="Monitor synthetic farm plots, simulate climate stress, and guide cooperative irrigation.",
        capabilities=["Plot Moisture Telemetry", "Yield Forecast Engine", "Irrigation Advisories"],
        live_url="/demos/live/agribusiness",
        state_endpoint="/api/v1/live/agribusiness/state",
        simulate_endpoint="/api/v1/live/agribusiness/simulate",
    ),
]

CATALOG_BY_INDUSTRY = {item.industry: item for item in CATALOG_ITEMS}


def get_live_catalog() -> LiveDemoCatalogResponse:
    resp = LiveDemoCatalogResponse(demos=CATALOG_ITEMS, synthetic_only=True)
    _enforce_guardrail(resp.model_dump())
    return resp


# ---------------------------------------------------------------------------
# 1. Retail — Nexus Retail Group
# ---------------------------------------------------------------------------

_RETAIL_SKUS: list[dict] = [
    {
        "sku_id": "NX-101",
        "name": "SolarSmart Desk Lamp",
        "category": "Home Lighting",
        "current_stock": 140,
        "daily_demand": 22,
        "unit_price_usd": 49.0,
    },
    {
        "sku_id": "NX-204",
        "name": "AeroBrew Thermal Kettle",
        "category": "Kitchen Essentials",
        "current_stock": 65,
        "daily_demand": 18,
        "unit_price_usd": 84.0,
    },
    {
        "sku_id": "NX-309",
        "name": "NordicWeave Travel Blanket",
        "category": "Lifestyle",
        "current_stock": 310,
        "daily_demand": 25,
        "unit_price_usd": 36.0,
    },
    {
        "sku_id": "NX-415",
        "name": "PureAir Compact Purifier",
        "category": "Smart Home",
        "current_stock": 42,
        "daily_demand": 14,
        "unit_price_usd": 129.0,
    },
]


def _retail_risk(days_cover: float, lead_time: int = 5) -> str:
    if days_cover <= max(2.0, lead_time * 0.5):
        return "CRITICAL"
    if days_cover <= lead_time:
        return "HIGH"
    if days_cover <= lead_time * 1.8:
        return "MEDIUM"
    return "LOW"


def get_retail_state() -> RetailStateResponse:
    skus = []
    for raw in _RETAIL_SKUS:
        days_cover = round(raw["current_stock"] / raw["daily_demand"], 1)
        skus.append(
            RetailSku(
                **raw,
                days_of_cover=days_cover,
                risk_level=_retail_risk(days_cover),
            )
        )
    resp = RetailStateResponse(
        fictional_company="Nexus Retail Group",
        store_region="Metro North Distribution Cluster",
        skus=skus,
        synthetic_only=True,
    )
    _enforce_guardrail(resp.model_dump())
    return resp


def simulate_retail(req: RetailSimulateRequest) -> RetailSimulateResponse:
    sku = next((s for s in _RETAIL_SKUS if s["sku_id"] == req.sku_id), None)
    if sku is None:
        raise KeyError(f"Unknown synthetic SKU: {req.sku_id}")

    promo_lift = 1.0 + (req.promo_discount_pct * 0.012)
    surge_factor = 1.0 + (req.demand_surge_pct / 100.0)
    projected_daily = round(max(1.0, sku["daily_demand"] * surge_factor * promo_lift), 1)
    days_until_stockout = round(sku["current_stock"] / projected_daily, 1)
    risk = _retail_risk(days_until_stockout, req.lead_time_days)

    target_stock = int(projected_daily * (req.lead_time_days + 7))
    reorder_units = max(0, target_stock - sku["current_stock"])
    effective_price = sku["unit_price_usd"] * (1.0 - req.promo_discount_pct / 100.0)
    sellable_7d = min(projected_daily * 7, sku["current_stock"] + reorder_units)
    projected_7d_revenue = round(sellable_7d * effective_price, 2)

    fallback = (
        f"Nexus Retail Group projects {days_until_stockout} days of cover for {sku['name']} "
        f"({risk} risk). Triggering a replenishment order of {reorder_units} synthetic units "
        f"protects 7-day promotional revenue at ${projected_7d_revenue:,.2f}."
    )
    insight, source = gemini.generate_live_insight(
        industry="retail",
        company="Nexus Retail Group",
        context_summary=(
            f"sku={sku['sku_id']}, projected_daily={projected_daily}, "
            f"days_until_stockout={days_until_stockout}, risk={risk}, reorder={reorder_units}"
        ),
        fallback_insight=fallback,
    )

    resp = RetailSimulateResponse(
        fictional_company="Nexus Retail Group",
        sku_id=sku["sku_id"],
        sku_name=sku["name"],
        projected_daily_demand=projected_daily,
        days_until_stockout=days_until_stockout,
        risk_level=risk,
        recommended_reorder_units=reorder_units,
        projected_7d_revenue_usd=projected_7d_revenue,
        executive_insight=insight,
        insight_source=source,
        synthetic_only=True,
    )
    _enforce_guardrail(resp.model_dump())
    return resp


# ---------------------------------------------------------------------------
# 2. Healthcare — ClearPath Medical Systems
# ---------------------------------------------------------------------------

_BASE_CLINIC_QUEUE: list[dict] = [
    {
        "case_id": "CP-401",
        "fictional_patient": "Elena Vance",
        "department": "Cardiology Intake",
        "acuity": "URGENT",
        "estimated_minutes": 25,
        "assigned_room": "Room A1",
    },
    {
        "case_id": "CP-402",
        "fictional_patient": "Marcus Thorne",
        "department": "General Diagnostics",
        "acuity": "STANDARD",
        "estimated_minutes": 18,
        "assigned_room": "Room B2",
    },
    {
        "case_id": "CP-403",
        "fictional_patient": "Priya Nair",
        "department": "Orthopedic Triage",
        "acuity": "PRIORITY",
        "estimated_minutes": 20,
        "assigned_room": "Room A2",
    },
    {
        "case_id": "CP-404",
        "fictional_patient": "Lucas Prado",
        "department": "Preventive Care",
        "acuity": "STANDARD",
        "estimated_minutes": 15,
        "assigned_room": "Room B3",
    },
    {
        "case_id": "CP-405",
        "fictional_patient": "Sofia Lind",
        "department": "Respiratory Clinic",
        "acuity": "PRIORITY",
        "estimated_minutes": 22,
        "assigned_room": "Room C1",
    },
]

_BASELINE_WAIT_MIN = 28.0


def get_healthcare_state() -> HealthcareStateResponse:
    queue = [ClinicQueueItem(**item) for item in _BASE_CLINIC_QUEUE]
    resp = HealthcareStateResponse(
        fictional_company="ClearPath Medical Systems",
        clinic_unit="Harborview Outpatient Pavilion",
        baseline_avg_wait_min=_BASELINE_WAIT_MIN,
        total_rooms=6,
        queue=queue,
        synthetic_only=True,
    )
    _enforce_guardrail(resp.model_dump())
    return resp


def simulate_healthcare(req: HealthcareSimulateRequest) -> HealthcareSimulateResponse:
    items = [dict(item) for item in _BASE_CLINIC_QUEUE]
    for idx in range(req.incoming_urgent_cases):
        items.append(
            {
                "case_id": f"CP-U{idx + 1:02d}",
                "fictional_patient": f"Synthetic Intake {idx + 1}",
                "department": "Rapid Triage",
                "acuity": "URGENT",
                "estimated_minutes": 24,
                "assigned_room": f"Room R{(idx % req.available_rooms) + 1}",
            }
        )

    acuity_rank = {"URGENT": 0, "PRIORITY": 1, "STANDARD": 2}
    if req.triage_strategy == "severity_first":
        items.sort(key=lambda x: (acuity_rank[x["acuity"]], -x["estimated_minutes"]))
        strategy_factor = 0.92
    elif req.triage_strategy == "fast_track":
        items.sort(key=lambda x: (0 if x["acuity"] == "URGENT" else 1, x["estimated_minutes"]))
        strategy_factor = 0.85
    else:
        items.sort(key=lambda x: (acuity_rank[x["acuity"]], x["estimated_minutes"]))
        strategy_factor = 0.88

    optimized: list[ClinicQueueItem] = []
    for idx, item in enumerate(items):
        item["assigned_room"] = f"Room {(idx % req.available_rooms) + 1}"
        optimized.append(ClinicQueueItem(**item))

    total_work_min = sum(i.estimated_minutes for i in optimized)
    projected_wait = round((total_work_min / (req.available_rooms * 1.45)) * strategy_factor, 1)
    wait_delta = round(projected_wait - _BASELINE_WAIT_MIN, 1)
    utilization = round(min(100.0, (len(optimized) / (req.available_rooms * 1.5)) * 100.0), 1)

    fallback = (
        f"ClearPath Medical Systems balanced {len(optimized)} synthetic cases across "
        f"{req.available_rooms} rooms using '{req.triage_strategy}'. Projected average wait is "
        f"{projected_wait} min ({wait_delta:+.1f} min vs baseline) at {utilization}% utilization."
    )
    guidance, source = gemini.generate_live_insight(
        industry="healthcare",
        company="ClearPath Medical Systems",
        context_summary=(
            f"cases={len(optimized)}, rooms={req.available_rooms}, strategy={req.triage_strategy}, "
            f"projected_wait={projected_wait}, utilization={utilization}%"
        ),
        fallback_insight=fallback,
    )

    resp = HealthcareSimulateResponse(
        fictional_company="ClearPath Medical Systems",
        triage_strategy=req.triage_strategy,
        projected_avg_wait_min=projected_wait,
        wait_time_delta_min=wait_delta,
        room_utilization_pct=utilization,
        optimized_queue=optimized,
        operational_guidance=guidance,
        insight_source=source,
        synthetic_only=True,
    )
    _enforce_guardrail(resp.model_dump())
    return resp


# ---------------------------------------------------------------------------
# 3. Finance — Meridian Capital Partners
# ---------------------------------------------------------------------------

_FINANCE_TXNS: list[dict] = [
    {
        "txn_id": "TXN-M901",
        "fictional_merchant": "Aurora Cloud Freight",
        "channel": "Corporate Wire",
        "amount_usd": 12400.0,
        "risk_band": "MEDIUM",
    },
    {
        "txn_id": "TXN-M902",
        "fictional_merchant": "Boreal Supply Co",
        "channel": "ACH Transfer",
        "amount_usd": 2150.0,
        "risk_band": "LOW",
    },
    {
        "txn_id": "TXN-M903",
        "fictional_merchant": "Vespera Digital Media",
        "channel": "Cross-Border Card",
        "amount_usd": 18900.0,
        "risk_band": "HIGH",
    },
]

_PORTFOLIOS: dict[str, list[dict]] = {
    "conservative": [
        {"asset_class": "Sovereign Fixed Income", "allocation_pct": 55.0},
        {"asset_class": "Investment-Grade Bonds", "allocation_pct": 25.0},
        {"asset_class": "Global Equities Index", "allocation_pct": 10.0},
        {"asset_class": "Liquidity Reserves", "allocation_pct": 10.0},
    ],
    "balanced": [
        {"asset_class": "Sovereign Fixed Income", "allocation_pct": 35.0},
        {"asset_class": "Green Infrastructure", "allocation_pct": 20.0},
        {"asset_class": "Global Equities Index", "allocation_pct": 35.0},
        {"asset_class": "Liquidity Reserves", "allocation_pct": 10.0},
    ],
    "growth": [
        {"asset_class": "Sovereign Fixed Income", "allocation_pct": 15.0},
        {"asset_class": "Green Infrastructure", "allocation_pct": 25.0},
        {"asset_class": "Global Equities Index", "allocation_pct": 55.0},
        {"asset_class": "Liquidity Reserves", "allocation_pct": 5.0},
    ],
}


def get_finance_state() -> FinanceStateResponse:
    resp = FinanceStateResponse(
        fictional_company="Meridian Capital Partners",
        desk_name="Synthetic Risk & Treasury Desk",
        recent_transactions=[SyntheticTransaction(**t) for t in _FINANCE_TXNS],
        baseline_portfolio=[PortfolioSlice(**p) for p in _PORTFOLIOS["balanced"]],
        synthetic_only=True,
    )
    _enforce_guardrail(resp.model_dump())
    return resp


def simulate_finance(req: FinanceSimulateRequest) -> FinanceSimulateResponse:
    score = 10
    signals: list[str] = []

    if req.transaction_amount_usd >= 25000:
        score += 38
        signals.append("High-value synthetic transfer above $25,000 threshold")
    elif req.transaction_amount_usd >= 5000:
        score += 20
        signals.append("Elevated transfer amount above $5,000 baseline")

    if req.velocity_per_hour >= 10:
        score += 32
        signals.append(f"Burst velocity detected ({req.velocity_per_hour} txns/hour)")
    elif req.velocity_per_hour >= 4:
        score += 15
        signals.append(f"Moderate transaction velocity ({req.velocity_per_hour} txns/hour)")

    if req.cross_border:
        score += 18
        signals.append("Cross-border corridor requires enhanced synthetic AML check")

    score = min(100, score)
    if score >= 70:
        decision = "BLOCK"
    elif score >= 40:
        decision = "REVIEW"
    else:
        decision = "APPROVE"

    if not signals:
        signals.append("Within normal synthetic behavioral baseline")

    portfolio = [PortfolioSlice(**p) for p in _PORTFOLIOS[req.risk_profile]]
    fallback = (
        f"Meridian Capital Partners scored this synthetic transaction at {score}/100 ({decision}). "
        f"Portfolio allocation aligned to the '{req.risk_profile}' mandate with zero real account exposure."
    )
    note, source = gemini.generate_live_insight(
        industry="finance",
        company="Meridian Capital Partners",
        context_summary=(
            f"amount_usd={req.transaction_amount_usd}, velocity={req.velocity_per_hour}, "
            f"cross_border={req.cross_border}, score={score}, decision={decision}"
        ),
        fallback_insight=fallback,
    )

    resp = FinanceSimulateResponse(
        fictional_company="Meridian Capital Partners",
        fraud_risk_score=score,
        decision=decision,
        triggered_signals=signals,
        recommended_portfolio=portfolio,
        compliance_note=note,
        insight_source=source,
        synthetic_only=True,
    )
    _enforce_guardrail(resp.model_dump())
    return resp


# ---------------------------------------------------------------------------
# 4. Logistics — SwiftRoute Solutions
# ---------------------------------------------------------------------------

_BASE_ROUTES: list[dict] = [
    {"route_id": "RT-NORTH-01", "zone": "Northgate District", "stops": 18, "eta_minutes": 95, "sla_status": "ON_TIME"},
    {"route_id": "RT-EAST-04", "zone": "Eastport Corridor", "stops": 22, "eta_minutes": 115, "sla_status": "ON_TIME"},
    {"route_id": "RT-WEST-07", "zone": "Westridge Valley", "stops": 15, "eta_minutes": 88, "sla_status": "ON_TIME"},
    {"route_id": "RT-SOUTH-09", "zone": "Southbay Docks", "stops": 20, "eta_minutes": 110, "sla_status": "AT_RISK"},
]


def get_logistics_state() -> LogisticsStateResponse:
    resp = LogisticsStateResponse(
        fictional_company="SwiftRoute Solutions",
        hub_name="Central Metro Cross-Dock",
        baseline_sla_pct=96.5,
        active_routes=[DeliveryRoute(**r) for r in _BASE_ROUTES],
        synthetic_only=True,
    )
    _enforce_guardrail(resp.model_dump())
    return resp


def simulate_logistics(req: LogisticsSimulateRequest) -> LogisticsSimulateResponse:
    weather_penalty = {"clear": 0, "rain": 14, "storm": 34}[req.weather_severity]
    vehicle_relief = max(0, (req.active_vehicles - 6) * 4)

    rerouted: list[DeliveryRoute] = []
    on_time_count = 0
    for idx, base in enumerate(_BASE_ROUTES):
        extra_stops = req.priority_stops // len(_BASE_ROUTES) + (1 if idx < req.priority_stops % len(_BASE_ROUTES) else 0)
        new_eta = max(45, base["eta_minutes"] + weather_penalty + req.traffic_delay_min + extra_stops * 2 - vehicle_relief)
        if new_eta <= 120:
            status = "ON_TIME"
            on_time_count += 1
        elif new_eta <= 145:
            status = "AT_RISK"
        else:
            status = "DELAYED"
        rerouted.append(
            DeliveryRoute(
                route_id=base["route_id"],
                zone=base["zone"],
                stops=base["stops"] + extra_stops,
                eta_minutes=new_eta,
                sla_status=status,
            )
        )

    projected_sla = round(max(55.0, min(99.5, 70.0 + (on_time_count / len(rerouted)) * 28.0)), 1)
    distance_saved = round(min(22.0, 6.5 + req.active_vehicles * 0.7), 1)
    actions = [
        f"Rebalanced {req.priority_stops} priority stops across {req.active_vehicles} active fleet units.",
        f"Applied {req.weather_severity}-weather routing buffers (+{weather_penalty} min safety margin).",
    ]
    if projected_sla < 90.0:
        actions.append("Activate 2 reserve electric vans from Central Metro Cross-Dock to recover SLA.")

    fallback = (
        f"SwiftRoute Solutions recalculated 4 synthetic corridors under '{req.weather_severity}' conditions. "
        f"Projected on-time SLA is {projected_sla}% with {distance_saved}% estimated distance savings."
    )
    insight, source = gemini.generate_live_insight(
        industry="logistics",
        company="SwiftRoute Solutions",
        context_summary=(
            f"weather={req.weather_severity}, traffic_delay={req.traffic_delay_min}, "
            f"vehicles={req.active_vehicles}, projected_sla={projected_sla}%"
        ),
        fallback_insight=fallback,
    )

    resp = LogisticsSimulateResponse(
        fictional_company="SwiftRoute Solutions",
        projected_sla_pct=projected_sla,
        estimated_distance_saved_pct=distance_saved,
        rerouted_plan=rerouted,
        dispatch_actions=actions,
        executive_insight=insight,
        insight_source=source,
        synthetic_only=True,
    )
    _enforce_guardrail(resp.model_dump())
    return resp


# ---------------------------------------------------------------------------
# 5. Agribusiness — AgroVerde Horizonte
# ---------------------------------------------------------------------------

_FARM_PLOTS: list[dict] = [
    {
        "plot_id": "TALHAO-A1",
        "crop_variety": "Soybean Horizon-9",
        "area_hectares": 120.0,
        "soil_moisture_pct": 54.0,
        "temperature_c": 27.5,
        "baseline_yield_tons_ha": 4.2,
    },
    {
        "plot_id": "TALHAO-B2",
        "crop_variety": "Arabica Verde Reserve",
        "area_hectares": 85.0,
        "soil_moisture_pct": 46.0,
        "temperature_c": 24.0,
        "baseline_yield_tons_ha": 2.9,
    },
    {
        "plot_id": "TALHAO-C3",
        "crop_variety": "Corn Solis-4",
        "area_hectares": 150.0,
        "soil_moisture_pct": 38.0,
        "temperature_c": 31.0,
        "baseline_yield_tons_ha": 7.6,
    },
    {
        "plot_id": "TALHAO-D4",
        "crop_variety": "Cane Aurora",
        "area_hectares": 210.0,
        "soil_moisture_pct": 61.0,
        "temperature_c": 28.0,
        "baseline_yield_tons_ha": 82.0,
    },
]


def _agro_stress(moisture: float, temp: float) -> str:
    if moisture < 22 or temp > 39:
        return "CRITICAL"
    if moisture < 35 or temp > 34:
        return "STRESS"
    if moisture < 48 or temp > 31:
        return "WATCH"
    return "OPTIMAL"


def get_agribusiness_state() -> AgribusinessStateResponse:
    plots = [
        FarmPlot(**p, stress_index=_agro_stress(p["soil_moisture_pct"], p["temperature_c"]))
        for p in _FARM_PLOTS
    ]
    resp = AgribusinessStateResponse(
        fictional_company="AgroVerde Horizonte",
        cooperative_region="Cerrado Sul Synthetic Cooperative",
        plots=plots,
        synthetic_only=True,
    )
    _enforce_guardrail(resp.model_dump())
    return resp


def simulate_agribusiness(req: AgribusinessSimulateRequest) -> AgribusinessSimulateResponse:
    plot = next((p for p in _FARM_PLOTS if p["plot_id"] == req.plot_id), None)
    if plot is None:
        raise KeyError(f"Unknown synthetic farm plot: {req.plot_id}")

    effective_moisture = min(100.0, req.soil_moisture_pct + req.rainfall_mm * 0.18)
    stress = _agro_stress(effective_moisture, req.temperature_c)

    moisture_factor = 1.0 - abs(effective_moisture - 58.0) * 0.0045
    heat_penalty = max(0.0, (req.temperature_c - 31.0) * 0.018)
    multiplier = max(0.55, min(1.18, moisture_factor - heat_penalty))

    projected_yield = round(plot["baseline_yield_tons_ha"] * multiplier, 2)
    yield_delta_pct = round(((projected_yield - plot["baseline_yield_tons_ha"]) / plot["baseline_yield_tons_ha"]) * 100.0, 1)
    recommended_irrigation = round(max(0.0, (55.0 - effective_moisture) * 0.65), 1)

    fallback = (
        f"AgroVerde Horizonte ({plot['plot_id']} — {plot['crop_variety']}) shows '{stress}' water status "
        f"with projected yield of {projected_yield} tons/ha ({yield_delta_pct:+.1f}% vs baseline). "
        f"Recommended pivot irrigation: {recommended_irrigation} mm."
    )
    alert, source = gemini.generate_live_insight(
        industry="agribusiness",
        company="AgroVerde Horizonte",
        context_summary=(
            f"plot={plot['plot_id']}, crop={plot['crop_variety']}, stress={stress}, "
            f"projected_yield={projected_yield}, irrigation_mm={recommended_irrigation}"
        ),
        fallback_insight=fallback,
    )

    resp = AgribusinessSimulateResponse(
        fictional_company="AgroVerde Horizonte",
        plot_id=plot["plot_id"],
        crop_variety=plot["crop_variety"],
        projected_yield_tons_ha=projected_yield,
        yield_delta_pct=yield_delta_pct,
        water_stress_index=stress,
        recommended_irrigation_mm=recommended_irrigation,
        harvest_alert=alert,
        insight_source=source,
        synthetic_only=True,
    )
    _enforce_guardrail(resp.model_dump())
    return resp
