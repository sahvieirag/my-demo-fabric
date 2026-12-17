from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class IndustryTemplate(BaseModel):
    id: str
    name: str
    description: str
    fictional_company: str
    sample_personas: list[str]
    sample_scenario_themes: list[str]


INDUSTRIES: list[IndustryTemplate] = [
    IndustryTemplate(
        id="retail",
        name="Retail",
        description="Synthetic retail demonstration industry for fictional consumer goods scenarios",
        fictional_company="Nexus Retail Group",
        sample_personas=["Store Manager", "Inventory Analyst", "Customer Experience Lead"],
        sample_scenario_themes=["Demand Forecasting", "Supply Chain Optimization", "Loyalty Program Analytics"],
    ),
    IndustryTemplate(
        id="healthcare",
        name="Healthcare",
        description="Synthetic healthcare demonstration industry for fictional clinical and administrative scenarios",
        fictional_company="ClearPath Medical Systems",
        sample_personas=["Clinic Administrator", "Patient Flow Coordinator", "Healthcare Data Analyst"],
        sample_scenario_themes=["Patient Scheduling Optimization", "Resource Allocation", "Billing Workflow Automation"],
    ),
    IndustryTemplate(
        id="finance",
        name="Finance",
        description="Synthetic finance demonstration industry for fictional banking and investment scenarios",
        fictional_company="Meridian Capital Partners",
        sample_personas=["Risk Analyst", "Portfolio Manager", "Compliance Officer"],
        sample_scenario_themes=["Fraud Detection Simulation", "Portfolio Rebalancing", "Regulatory Reporting Automation"],
    ),
    IndustryTemplate(
        id="logistics",
        name="Logistics",
        description="Synthetic logistics demonstration industry for fictional supply chain and delivery scenarios",
        fictional_company="SwiftRoute Solutions",
        sample_personas=["Fleet Coordinator", "Warehouse Supervisor", "Route Optimization Analyst"],
        sample_scenario_themes=["Last-Mile Delivery Optimization", "Inventory Replenishment", "Carrier Performance Tracking"],
    ),
    IndustryTemplate(
        id="agribusiness",
        name="Agribusiness",
        description="Synthetic agribusiness demonstration industry for fictional cooperative and farm data scenarios",
        fictional_company="AgroVerde Horizonte",
        sample_personas=[
            "Valentina Ríos – Field Operations Director",
            "Mateo Sandoval – Data Agronomist",
        ],
        sample_scenario_themes=[
            "Crop Telemetry Analytics",
            "Harvest Forecasting",
            "Synthetic Farm Yield Optimization",
            "Cooperative Logistics Planning",
        ],
    ),
]


@router.get("/industries", response_model=list[IndustryTemplate])
async def get_industries():
    return INDUSTRIES
