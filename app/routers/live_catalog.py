from fastapi import APIRouter
from pydantic import BaseModel


class LiveDemoDescriptor(BaseModel):
    industry_id: str
    display_name: str
    fictional_company: str
    description: str
    demo_url: str
    state_url: str
    simulate_url: str
    synthetic_only: bool = True


LIVE_DESCRIPTORS: list[LiveDemoDescriptor] = [
    LiveDemoDescriptor(
        industry_id="retail",
        display_name="Retail",
        fictional_company="Nexus Retail Group",
        description="Demand forecasting & smart inventory optimization for Nexus Retail Group",
        demo_url="/demos/live/retail",
        state_url="/api/v1/live/retail/state",
        simulate_url="/api/v1/live/retail/simulate",
    ),
    LiveDemoDescriptor(
        industry_id="healthcare",
        display_name="Healthcare",
        fictional_company="ClearPath Medical Systems",
        description="Patient flow & smart scheduling for ClearPath Medical Systems",
        demo_url="/demos/live/healthcare",
        state_url="/api/v1/live/healthcare/state",
        simulate_url="/api/v1/live/healthcare/simulate",
    ),
    LiveDemoDescriptor(
        industry_id="finance",
        display_name="Finance",
        fictional_company="Meridian Capital Partners",
        description="Fraud detection & portfolio risk analysis for Meridian Capital Partners",
        demo_url="/demos/live/finance",
        state_url="/api/v1/live/finance/state",
        simulate_url="/api/v1/live/finance/simulate",
    ),
    LiveDemoDescriptor(
        industry_id="logistics",
        display_name="Logistics",
        fictional_company="SwiftRoute Solutions",
        description="Last-mile route & fleet optimization for SwiftRoute Solutions",
        demo_url="/demos/live/logistics",
        state_url="/api/v1/live/logistics/state",
        simulate_url="/api/v1/live/logistics/simulate",
    ),
    LiveDemoDescriptor(
        industry_id="agribusiness",
        display_name="Agribusiness",
        fictional_company="AgroVerde Horizonte",
        description="Crop telemetry & harvest forecasting for AgroVerde Horizonte",
        demo_url="/demos/live/agribusiness",
        state_url="/api/v1/live/agribusiness/state",
        simulate_url="/api/v1/live/agribusiness/simulate",
    ),
]

router = APIRouter(tags=["live-catalog"])


@router.get("/live/catalog", response_model=list[LiveDemoDescriptor])
async def live_catalog() -> list[LiveDemoDescriptor]:
    """Return all 5 live demo descriptors. All entries are synthetic_only=True."""
    return LIVE_DESCRIPTORS
