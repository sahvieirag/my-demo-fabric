from pydantic import BaseModel, Field, field_validator

VALID_INDUSTRIES = {"retail", "healthcare", "finance", "logistics", "agribusiness"}


class DemoRequest(BaseModel):
    industry: str
    num_steps: int = Field(default=5, ge=1, le=10)

    @field_validator("industry")
    @classmethod
    def validate_industry(cls, v: str) -> str:
        if v not in VALID_INDUSTRIES:
            raise ValueError(f"industry must be one of {sorted(VALID_INDUSTRIES)}")
        return v


class PersonaModel(BaseModel):
    name: str
    role: str


class DemoResponse(BaseModel):
    demo_id: str
    industry: str
    fictional_company: str
    personas: list[PersonaModel]
    scenario_steps: list[str]
    synthetic_only: bool = True
    created_at: str
