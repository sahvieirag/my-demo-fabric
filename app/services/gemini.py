import json
import logging
import os

logger = logging.getLogger(__name__)

GCP_PROJECT = os.getenv("GCP_PROJECT_ID", "")
GCP_LOCATION = os.getenv("GCP_LOCATION", "us-central1")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def generate_demo_scenario(industry: str, num_steps: int) -> dict:
    """
    Call Vertex AI Gemini to generate a fictional demo scenario.
    Returns dict with fictional_company, personas (list of dicts), scenario_steps (list of str).
    Raises RuntimeError on any failure (caller returns HTTP 503).
    """
    try:
        import vertexai
        from vertexai.generative_models import GenerationConfig, GenerativeModel

        vertexai.init(project=GCP_PROJECT, location=GCP_LOCATION)
        model = GenerativeModel(GEMINI_MODEL)

        prompt = f"""Generate a fictional business demonstration scenario for the {industry} industry.

IMPORTANT: Use ONLY fictional, made-up company names and fictional person names. Never use real brands, real companies, or real public figures.

Return a JSON object with exactly these fields:
{{
  "fictional_company": "<completely made-up company name>",
  "personas": [
    {{"name": "<fictional full name>", "role": "<job title>"}},
    {{"name": "<fictional full name>", "role": "<job title>"}}
  ],
  "scenario_steps": [
    "<step 1 description>",
    "<step 2 description>",
    ...
  ]
}}

Generate exactly {num_steps} scenario steps relevant to {industry}.
All names and company names must be entirely fictional and synthetic.
Return only valid JSON, no markdown code blocks."""

        config = GenerationConfig(response_mime_type="application/json", temperature=0.7)
        response = model.generate_content(prompt, generation_config=config)

        raw = response.text.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            raw = raw.removeprefix("json")

        data = json.loads(raw)
        return {
            "fictional_company": str(data.get("fictional_company", "Nexus Group")),
            "personas": data.get("personas", [{"name": "Alex Rivera", "role": "Manager"}]),
            "scenario_steps": data.get("scenario_steps", ["Step 1: Initialize scenario"]),
        }
    except Exception as e:
        logger.error("Gemini generation failed: %s", e)
        raise RuntimeError(f"Demo generation service unavailable: {e}") from e


def generate_live_insight(
    industry: str,
    company: str,
    context_summary: str,
    fallback_insight: str,
) -> tuple[str, str]:
    """
    Attempt to enrich a live industry simulation with an executive insight from Vertex AI Gemini.
    Falls back cleanly to the deterministic synthetic insight when GCP_PROJECT_ID is unset
    or Vertex AI is unavailable (offline-safe, zero credential leakage).
    Returns (insight_text, insight_source).
    """
    if not GCP_PROJECT:
        return fallback_insight, "synthetic_engine"

    try:
        import vertexai
        from vertexai.generative_models import GenerationConfig, GenerativeModel

        vertexai.init(project=GCP_PROJECT, location=GCP_LOCATION)
        model = GenerativeModel(GEMINI_MODEL)
        prompt = (
            f"You are an executive advisor for the fictional {industry} company '{company}'. "
            "Provide a concise 2-sentence operational recommendation based on these synthetic metrics: "
            f"{context_summary}. Use strictly fictional entities and zero real brands or PII."
        )
        config = GenerationConfig(temperature=0.4, max_output_tokens=160)
        response = model.generate_content(prompt, generation_config=config)
        text = (response.text or "").strip()
        if text:
            return text, f"vertex_ai:{GEMINI_MODEL}"
    except Exception as exc:  # noqa: BLE001
        logger.warning("Vertex AI live insight fallback triggered for %s: %s", industry, exc)

    return fallback_insight, "synthetic_engine"
