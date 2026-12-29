from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field

class ExampleIn(BaseModel):
    prompt: str = Field(min_length=1, max_length=12000)
    expected: str = Field(min_length=1, max_length=12000)
    required_terms: list[str] = Field(default_factory=list)
    reference_context: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

class DatasetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = ""

class DatasetOut(BaseModel):
    id: int
    name: str
    description: str
    created_at: datetime

class DatasetDetail(DatasetOut):
    examples: list[dict[str, Any]]

class EvaluateIn(BaseModel):
    prompt: str
    expected: str | None = None
    actual: str
    required_terms: list[str] = Field(default_factory=list)
    reference_context: str | None = None

class Metric(BaseModel):
    score: float
    explanation: str

class EvaluateOut(BaseModel):
    overall_score: float
    metrics: dict[str, Metric]
    flags: list[str]

class RunCreate(BaseModel):
    dataset_id: int
    model_name: str = "manual"
    outputs: list[str] = Field(min_length=1)

class RunOut(BaseModel):
    id: int
    dataset_id: int
    model_name: str
    overall_score: float
    example_count: int
    created_at: datetime
