import json
import logging
import os

logger = logging.getLogger(__name__)

GCP_PROJECT = os.getenv("GCP_PROJECT_ID", "")
GCP_LOCATION = os.getenv("GCP_LOCATION", "us-central1")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash-002")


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
        # Strip markdown code blocks if present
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
