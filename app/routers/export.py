import json
import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services import firestore_client as fs
from app.services import gcs_client as gcs
from app.services import guardrail

logger = logging.getLogger(__name__)
router = APIRouter()


class ExportResponse(BaseModel):
    demo_id: str
    export_path: str
    files: list[str]
    synthetic_only: bool = True


def _build_markdown(demo: dict) -> str:
    company = demo.get("fictional_company", "Unknown Company")
    industry = demo.get("industry", "unknown")
    created_at = demo.get("created_at", "unknown")
    personas = demo.get("personas", [])
    steps = demo.get("scenario_steps", [])

    persona_lines = "\n".join(
        f"- **{p['name'] if isinstance(p, dict) else p.name}** "
        f"({p['role'] if isinstance(p, dict) else p.role})"
        for p in personas
    )
    step_lines = "\n".join(f"{i+1}. {step}" for i, step in enumerate(steps))

    return f"""# Demo Scenario: {company}

**Industry:** {industry}
**Generated:** {created_at}
**Synthetic Data:** All personas, company names, and scenarios are 100% fictional and synthetic.

## Personas

{persona_lines}

## Scenario Steps

{step_lines}
"""


@router.post("/demos/{demo_id}/export", response_model=ExportResponse)
async def export_demo(demo_id: str) -> ExportResponse:
    # 1. Fetch demo from Firestore
    try:
        demo = fs.get_demo(demo_id)
    except Exception as exc:  # noqa: BLE001
        logger.error("Firestore get failed for export demo_id=%s: %s", demo_id, exc)
        raise HTTPException(status_code=503, detail="demo retrieval temporarily unavailable")

    if demo is None:
        raise HTTPException(status_code=404, detail="demo not found")

    # 2. Run guardrail (fail-closed) BEFORE any GCS write
    try:
        guardrail.assert_fictional_compliance(demo)
    except ValueError:
        logger.warning("Guardrail fired on export for demo_id=%s", demo_id)
        raise HTTPException(status_code=422, detail="scenario contains non-fictional content")

    # 3. Build export content
    json_data = json.dumps(demo, indent=2, default=str)
    md_data = _build_markdown(demo)

    # 4. Write to GCS
    try:
        export_path = gcs.write_export(demo_id, json_data, md_data)
    except RuntimeError as exc:
        logger.error("GCS export failed for demo_id=%s: %s", demo_id, exc)
        raise HTTPException(status_code=503, detail="export service temporarily unavailable")

    return ExportResponse(
        demo_id=demo_id,
        export_path=export_path,
        files=["scenario.json", "scenario.md"],
        synthetic_only=True,
    )
