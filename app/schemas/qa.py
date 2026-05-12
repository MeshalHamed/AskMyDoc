from pydantic import BaseModel, Field


class AskResponse(BaseModel):
    question: str
    english_answer: str = Field(..., description="Concise answer in English")
    arabic_answer: str = Field(..., description="Concise answer in Arabic")
    source_type: str = Field(..., examples=["text", "pdf"])


class HealthResponse(BaseModel):
    status: str
