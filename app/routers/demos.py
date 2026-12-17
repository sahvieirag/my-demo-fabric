import logging
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException

from app.models.demo import DemoRequest, DemoResponse, PersonaModel
from app.services import firestore_client as fs
from app.services import gemini, guardrail

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/demos", response_model=DemoResponse)
async def create_demo(req: DemoRequest) -> DemoResponse:
    # 1. Generate scenario via Gemini
    try:
        scenario = gemini.generate_demo_scenario(req.industry, req.num_steps)
    except RuntimeError as e:
        logger.error("Gemini failure: %s", e)
        raise HTTPException(status_code=503, detail="demo generation service temporarily unavailable")

    # 2. Build demo object
    demo_id = str(uuid.uuid4())
    created_at = datetime.now(UTC).isoformat()

    personas = [PersonaModel(**p) if isinstance(p, dict) else p for p in scenario.get("personas", [])]

    demo_data = {
        "demo_id": demo_id,
        "industry": req.industry,
        "fictional_company": scenario.get("fictional_company", "Synthetic Corp"),
        "personas": [p.model_dump() for p in personas],
        "scenario_steps": scenario.get("scenario_steps", []),
        "synthetic_only": True,
        "created_at": created_at,
    }

    # 3. Guardrail check (fail-closed) — before persist and before return
    try:
        guardrail.assert_fictional_compliance(demo_data)
    except ValueError:
        logger.warning("Guardrail fired on generated scenario for industry=%s", req.industry)
        raise HTTPException(status_code=422, detail="scenario contains non-fictional content")

    # 4. Persist to Firestore
    try:
        fs.save_demo(demo_id, demo_data)
    except Exception as e:  # noqa: BLE001
        logger.error("Firestore save failed: %s", e)
        raise HTTPException(status_code=503, detail="demo persistence temporarily unavailable")

    return DemoResponse(**demo_data)


@router.get("/demos", response_model=list[DemoResponse])
async def list_demos() -> list[DemoResponse]:
    try:
        items = fs.list_demos()
    except Exception as e:  # noqa: BLE001
        logger.error("Firestore list failed: %s", e)
        raise HTTPException(status_code=503, detail="demo list temporarily unavailable")
    return [DemoResponse(**item) for item in items]


@router.get("/demos/{demo_id}", response_model=DemoResponse)
async def get_demo(demo_id: str) -> DemoResponse:
    try:
        item = fs.get_demo(demo_id)
    except Exception as e:  # noqa: BLE001
        logger.error("Firestore get failed: %s", e)
        raise HTTPException(status_code=503, detail="demo retrieval temporarily unavailable")
    if item is None:
        raise HTTPException(status_code=404, detail="demo not found")
    return DemoResponse(**item)
