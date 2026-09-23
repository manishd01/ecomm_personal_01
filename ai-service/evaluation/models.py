from pydantic import BaseModel, Field


class EvaluationSample(BaseModel):
    id: str
    question: str
    reference_answer: str
    relevant_sources: list[str] = Field(default_factory=list)
    expected: str


class EvaluationDataset(BaseModel):
    samples: list[EvaluationSample]
