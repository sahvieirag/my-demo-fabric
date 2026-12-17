from typing import Literal

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Base live-demo state model and per-industry typed subclasses
# ---------------------------------------------------------------------------


class LiveDemoState(BaseModel):
    """Base class for per-industry live demo state snapshots."""

    synthetic_only: bool = True
    fictional_company: str


class RetailLiveState(LiveDemoState):
    store_count: int = 142
    sku_count: int = 48500
    demand_forecast_accuracy: float = 0.91
    low_stock_alerts: int = 23
    top_demand_category: str = "Home & Garden"
    synthetic_personas: list[str] = [
        "Priya Nair – Head of Merchandising",
        "Carlos Vega – Inventory Analyst",
    ]


class HealthcareLiveState(LiveDemoState):
    active_patients: int = 312
    beds_available: int = 47
    avg_wait_minutes: int = 34
    scheduled_today: int = 189
    critical_alerts: int = 2
    synthetic_personas: list[str] = [
        "Dr. Amara Osei – Chief of Patient Flow",
        "Lena Hoffmann – Scheduling Coordinator",
    ]


class FinanceLiveState(LiveDemoState):
    portfolio_value_m: float = 2340.5
    active_positions: int = 87
    fraud_alerts_today: int = 3
    risk_score: float = 0.23
    top_sector: str = "Synthetic Tech Index"
    synthetic_personas: list[str] = [
        "Sofia Andrade – Head of Risk",
        "James Okafor – Fraud Analyst",
    ]


class LogisticsLiveState(LiveDemoState):
    active_routes: int = 58
    vehicles_in_fleet: int = 203
    on_time_rate: float = 0.94
    delayed_shipments: int = 11
    avg_route_minutes: int = 47
    synthetic_personas: list[str] = [
        "Marco Ferreira – Fleet Operations Director",
        "Yuki Tanaka – Route Optimization Lead",
    ]


class AgribusinessLiveState(LiveDemoState):
    monitored_hectares: int = 18400
    active_sensors: int = 2310
    soil_moisture_avg: float = 0.42
    harvest_forecast_tons: int = 8740
    crop_stress_alerts: int = 7
    synthetic_personas: list[str] = [
        "Valentina Ríos – Field Operations Director",
        "Mateo Sandoval – Data Agronomist",
    ]


# ---------------------------------------------------------------------------
# Unified scenario simulate schema
# ---------------------------------------------------------------------------


class ScenarioSimulateRequest(BaseModel):
    scenario: str
    parameters: dict = Field(default_factory=dict)


class ScenarioSimulateResponse(BaseModel):
    industry_id: str
    scenario: str
    result_summary: str
    scenario_steps: list[str]
    synthetic_only: bool = True
    fictional_company: str


class LiveDemoCatalogItem(BaseModel):
    industry: str
    title: str
    fictional_company: str
    headline: str
    capabilities: list[str]
    live_url: str
    state_endpoint: str
    simulate_endpoint: str
    synthetic_only: bool = True


class LiveDemoCatalogResponse(BaseModel):
    demos: list[LiveDemoCatalogItem]
    synthetic_only: bool = True


# --- Retail (Nexus Retail Group) ---


class RetailSku(BaseModel):
    sku_id: str
    name: str
    category: str
    current_stock: int = Field(ge=0)
    daily_demand: int = Field(ge=1)
    unit_price_usd: float = Field(gt=0)
    days_of_cover: float = Field(ge=0)
    risk_level: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]


class RetailStateResponse(BaseModel):
    industry: Literal["retail"] = "retail"
    fictional_company: str
    store_region: str
    skus: list[RetailSku]
    synthetic_only: bool = True


class RetailSimulateRequest(BaseModel):
    sku_id: str = Field(min_length=2, max_length=32)
    demand_surge_pct: int = Field(default=35, ge=-30, le=200)
    promo_discount_pct: int = Field(default=15, ge=0, le=60)
    lead_time_days: int = Field(default=5, ge=1, le=30)


class RetailSimulateResponse(BaseModel):
    industry: Literal["retail"] = "retail"
    fictional_company: str
    sku_id: str
    sku_name: str
    projected_daily_demand: float
    days_until_stockout: float
    risk_level: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    recommended_reorder_units: int = Field(ge=0)
    projected_7d_revenue_usd: float
    executive_insight: str
    insight_source: str
    synthetic_only: bool = True


# --- Healthcare (ClearPath Medical Systems) ---


class ClinicQueueItem(BaseModel):
    case_id: str
    fictional_patient: str
    department: str
    acuity: Literal["URGENT", "PRIORITY", "STANDARD"]
    estimated_minutes: int = Field(ge=5, le=180)
    assigned_room: str


class HealthcareStateResponse(BaseModel):
    industry: Literal["healthcare"] = "healthcare"
    fictional_company: str
    clinic_unit: str
    baseline_avg_wait_min: float
    total_rooms: int
    queue: list[ClinicQueueItem]
    synthetic_only: bool = True


class HealthcareSimulateRequest(BaseModel):
    incoming_urgent_cases: int = Field(default=2, ge=0, le=15)
    available_rooms: int = Field(default=5, ge=1, le=12)
    triage_strategy: Literal["severity_first", "balanced", "fast_track"] = "balanced"


class HealthcareSimulateResponse(BaseModel):
    industry: Literal["healthcare"] = "healthcare"
    fictional_company: str
    triage_strategy: str
    projected_avg_wait_min: float
    wait_time_delta_min: float
    room_utilization_pct: float
    optimized_queue: list[ClinicQueueItem]
    operational_guidance: str
    insight_source: str
    synthetic_only: bool = True


# --- Finance (Meridian Capital Partners) ---


class SyntheticTransaction(BaseModel):
    txn_id: str
    fictional_merchant: str
    channel: str
    amount_usd: float = Field(gt=0)
    risk_band: Literal["LOW", "MEDIUM", "HIGH"]


class PortfolioSlice(BaseModel):
    asset_class: str
    allocation_pct: float = Field(ge=0, le=100)


class FinanceStateResponse(BaseModel):
    industry: Literal["finance"] = "finance"
    fictional_company: str
    desk_name: str
    recent_transactions: list[SyntheticTransaction]
    baseline_portfolio: list[PortfolioSlice]
    synthetic_only: bool = True


class FinanceSimulateRequest(BaseModel):
    transaction_amount_usd: float = Field(default=4800.0, gt=0, le=500000)
    velocity_per_hour: int = Field(default=4, ge=1, le=50)
    cross_border: bool = True
    risk_profile: Literal["conservative", "balanced", "growth"] = "balanced"


class FinanceSimulateResponse(BaseModel):
    industry: Literal["finance"] = "finance"
    fictional_company: str
    fraud_risk_score: int = Field(ge=0, le=100)
    decision: Literal["APPROVE", "REVIEW", "BLOCK"]
    triggered_signals: list[str]
    recommended_portfolio: list[PortfolioSlice]
    compliance_note: str
    insight_source: str
    synthetic_only: bool = True


# --- Logistics (SwiftRoute Solutions) ---


class DeliveryRoute(BaseModel):
    route_id: str
    zone: str
    stops: int = Field(ge=1)
    eta_minutes: int = Field(ge=5)
    sla_status: Literal["ON_TIME", "AT_RISK", "DELAYED"]


class LogisticsStateResponse(BaseModel):
    industry: Literal["logistics"] = "logistics"
    fictional_company: str
    hub_name: str
    baseline_sla_pct: float
    active_routes: list[DeliveryRoute]
    synthetic_only: bool = True


class LogisticsSimulateRequest(BaseModel):
    weather_severity: Literal["clear", "rain", "storm"] = "rain"
    traffic_delay_min: int = Field(default=20, ge=0, le=120)
    active_vehicles: int = Field(default=8, ge=1, le=25)
    priority_stops: int = Field(default=12, ge=0, le=40)


class LogisticsSimulateResponse(BaseModel):
    industry: Literal["logistics"] = "logistics"
    fictional_company: str
    projected_sla_pct: float
    estimated_distance_saved_pct: float
    rerouted_plan: list[DeliveryRoute]
    dispatch_actions: list[str]
    executive_insight: str
    insight_source: str
    synthetic_only: bool = True


# --- Agribusiness (AgroVerde Horizonte) ---


class FarmPlot(BaseModel):
    plot_id: str
    crop_variety: str
    area_hectares: float = Field(gt=0)
    soil_moisture_pct: float = Field(ge=0, le=100)
    temperature_c: float
    baseline_yield_tons_ha: float = Field(gt=0)
    stress_index: Literal["OPTIMAL", "WATCH", "STRESS", "CRITICAL"]


class AgribusinessStateResponse(BaseModel):
    industry: Literal["agribusiness"] = "agribusiness"
    fictional_company: str
    cooperative_region: str
    plots: list[FarmPlot]
    synthetic_only: bool = True


class AgribusinessSimulateRequest(BaseModel):
    plot_id: str = Field(min_length=2, max_length=32)
    rainfall_mm: float = Field(default=25.0, ge=0, le=250)
    soil_moisture_pct: float = Field(default=42.0, ge=5, le=100)
    temperature_c: float = Field(default=29.0, ge=5, le=48)


class AgribusinessSimulateResponse(BaseModel):
    industry: Literal["agribusiness"] = "agribusiness"
    fictional_company: str
    plot_id: str
    crop_variety: str
    projected_yield_tons_ha: float
    yield_delta_pct: float
    water_stress_index: Literal["OPTIMAL", "WATCH", "STRESS", "CRITICAL"]
    recommended_irrigation_mm: float = Field(ge=0)
    harvest_alert: str
    insight_source: str
    synthetic_only: bool = True
