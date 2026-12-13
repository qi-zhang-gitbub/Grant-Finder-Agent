from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class Grant(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    funder: str
    url: str | None
    official_source: bool
    deadline: date | None
    rolling: bool
    status: Literal["open", "closed", "unknown"]
    award_min: int | None = Field(ge=0)
    award_max: int | None = Field(ge=0)
    evidence: str | None
    eligibility: Literal["eligible", "ineligible", "unknown"]
    fit: str

class GrantBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    grants: list[Grant]
