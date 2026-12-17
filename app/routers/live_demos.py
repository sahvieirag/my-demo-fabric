import logging

from fastapi import APIRouter, HTTPException

from app.models.live_demos import (
    AgribusinessLiveState,
    FinanceLiveState,
    HealthcareLiveState,
    LogisticsLiveState,
    RetailLiveState,
    ScenarioSimulateRequest,
    ScenarioSimulateResponse,
)
from app.services import live_demos as svc

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/live", tags=["live-demos"])


@router.get("/retail/state", response_model=RetailLiveState)
async def retail_state() -> RetailLiveState:
    return svc.get_retail_state()


@router.post("/retail/simulate", response_model=ScenarioSimulateResponse)
async def retail_simulate(req: ScenarioSimulateRequest) -> ScenarioSimulateResponse:
    try:
        return svc.simulate_live_scenario("retail", req.scenario)
    except ValueError:
        logger.warning("Guardrail fired on retail live simulation")
        raise HTTPException(status_code=422, detail="simulation contains non-fictional content")


@router.get("/healthcare/state", response_model=HealthcareLiveState)
async def healthcare_state() -> HealthcareLiveState:
    return svc.get_healthcare_state()


@router.post("/healthcare/simulate", response_model=ScenarioSimulateResponse)
async def healthcare_simulate(req: ScenarioSimulateRequest) -> ScenarioSimulateResponse:
    try:
        return svc.simulate_live_scenario("healthcare", req.scenario)
    except ValueError:
        logger.warning("Guardrail fired on healthcare live simulation")
        raise HTTPException(status_code=422, detail="simulation contains non-fictional content")


@router.get("/finance/state", response_model=FinanceLiveState)
async def finance_state() -> FinanceLiveState:
    return svc.get_finance_state()


@router.post("/finance/simulate", response_model=ScenarioSimulateResponse)
async def finance_simulate(req: ScenarioSimulateRequest) -> ScenarioSimulateResponse:
    try:
        return svc.simulate_live_scenario("finance", req.scenario)
    except ValueError:
        logger.warning("Guardrail fired on finance live simulation")
        raise HTTPException(status_code=422, detail="simulation contains non-fictional content")


@router.get("/logistics/state", response_model=LogisticsLiveState)
async def logistics_state() -> LogisticsLiveState:
    return svc.get_logistics_state()


@router.post("/logistics/simulate", response_model=ScenarioSimulateResponse)
async def logistics_simulate(req: ScenarioSimulateRequest) -> ScenarioSimulateResponse:
    try:
        return svc.simulate_live_scenario("logistics", req.scenario)
    except ValueError:
        logger.warning("Guardrail fired on logistics live simulation")
        raise HTTPException(status_code=422, detail="simulation contains non-fictional content")


@router.get("/agribusiness/state", response_model=AgribusinessLiveState)
async def agribusiness_state() -> AgribusinessLiveState:
    return svc.get_agribusiness_state()


@router.post("/agribusiness/simulate", response_model=ScenarioSimulateResponse)
async def agribusiness_simulate(req: ScenarioSimulateRequest) -> ScenarioSimulateResponse:
    try:
        return svc.simulate_live_scenario("agribusiness", req.scenario)
    except ValueError:
        logger.warning("Guardrail fired on agribusiness live simulation")
        raise HTTPException(status_code=422, detail="simulation contains non-fictional content")
