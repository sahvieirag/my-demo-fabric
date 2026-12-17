import logging

from fastapi import APIRouter
from pydantic import BaseModel

from app.services import guardrail

logger = logging.getLogger(__name__)
router = APIRouter()


class GuardrailTestRequest(BaseModel):
    text: str


class GuardrailTestResponse(BaseModel):
    allowed: bool
    reason: str
    matched_category: str | None = None


@router.post("/guardrail/test", response_model=GuardrailTestResponse)
async def test_guardrail(req: GuardrailTestRequest) -> GuardrailTestResponse:
    """
    Runs the deterministic fictional-only guardrail against the supplied text.
    Returns allowed=false (fail-closed) if any real company name, real public figure,
    or PII pattern is detected. Never persists anything. Never leaks stack traces.
    HTTP 200 on both allowed and blocked; HTTP 422 on malformed input (Pydantic).
    """
    result = guardrail.check_fictional_compliance_detailed(req.text)
    return GuardrailTestResponse(**result)
