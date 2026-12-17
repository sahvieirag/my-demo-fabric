import logging

from fastapi import APIRouter, HTTPException

from app.models.live_demos import (
    AgribusinessSimulateRequest,
    AgribusinessSimulateResponse,
    AgribusinessStateResponse,
    FinanceSimulateRequest,
    FinanceSimulateResponse,
    FinanceStateResponse,
    HealthcareSimulateRequest,
    HealthcareSimulateResponse,
    HealthcareStateResponse,
    LiveDemoCatalogResponse,
    LogisticsSimulateRequest,
    LogisticsSimulateResponse,
    LogisticsStateResponse,
    RetailSimulateRequest,
    RetailSimulateResponse,
    RetailStateResponse,
)
from app.services import live_demos as svc

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/live", tags=["live-demos"])


@router.get("/catalog", response_model=LiveDemoCatalogResponse)
async def live_catalog() -> LiveDemoCatalogResponse:
    return svc.get_live_catalog()


@router.get("/retail/state", response_model=RetailStateResponse)
async def retail_state() -> RetailStateResponse:
    return svc.get_retail_state()


@router.post("/retail/simulate", response_model=RetailSimulateResponse)
async def retail_simulate(req: RetailSimulateRequest) -> RetailSimulateResponse:
    try:
        return svc.simulate_retail(req)
    except KeyError:
        raise HTTPException(status_code=404, detail="synthetic SKU not found")
    except ValueError:
        logger.warning("Guardrail fired on retail live simulation")
        raise HTTPException(status_code=422, detail="simulation contains non-fictional content")


@router.get("/healthcare/state", response_model=HealthcareStateResponse)
async def healthcare_state() -> HealthcareStateResponse:
    return svc.get_healthcare_state()


@router.post("/healthcare/simulate", response_model=HealthcareSimulateResponse)
async def healthcare_simulate(req: HealthcareSimulateRequest) -> HealthcareSimulateResponse:
    try:
        return svc.simulate_healthcare(req)
    except ValueError:
        logger.warning("Guardrail fired on healthcare live simulation")
        raise HTTPException(status_code=422, detail="simulation contains non-fictional content")


@router.get("/finance/state", response_model=FinanceStateResponse)
async def finance_state() -> FinanceStateResponse:
    return svc.get_finance_state()


@router.post("/finance/simulate", response_model=FinanceSimulateResponse)
async def finance_simulate(req: FinanceSimulateRequest) -> FinanceSimulateResponse:
    try:
        return svc.simulate_finance(req)
    except ValueError:
        logger.warning("Guardrail fired on finance live simulation")
        raise HTTPException(status_code=422, detail="simulation contains non-fictional content")


@router.get("/logistics/state", response_model=LogisticsStateResponse)
async def logistics_state() -> LogisticsStateResponse:
    return svc.get_logistics_state()


@router.post("/logistics/simulate", response_model=LogisticsSimulateResponse)
async def logistics_simulate(req: LogisticsSimulateRequest) -> LogisticsSimulateResponse:
    try:
        return svc.simulate_logistics(req)
    except ValueError:
        logger.warning("Guardrail fired on logistics live simulation")
        raise HTTPException(status_code=422, detail="simulation contains non-fictional content")


@router.get("/agribusiness/state", response_model=AgribusinessStateResponse)
async def agribusiness_state() -> AgribusinessStateResponse:
    return svc.get_agribusiness_state()


@router.post("/agribusiness/simulate", response_model=AgribusinessSimulateResponse)
async def agribusiness_simulate(req: AgribusinessSimulateRequest) -> AgribusinessSimulateResponse:
    try:
        return svc.simulate_agribusiness(req)
    except KeyError:
        raise HTTPException(status_code=404, detail="synthetic farm plot not found")
    except ValueError:
        logger.warning("Guardrail fired on agribusiness live simulation")
        raise HTTPException(status_code=422, detail="simulation contains non-fictional content")
