from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from app.schemas.qa import AskResponse, HealthResponse
from app.services.qa_service import QAService, get_qa_service

router = APIRouter(tags=["AskMyDoc"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Lightweight health endpoint for uptime checks."""
    return HealthResponse(status="ok")


@router.post(
    "/ask",
    response_model=AskResponse,
    status_code=status.HTTP_200_OK,
    summary="Ask a question about plain text or an uploaded PDF",
)
async def ask_document(
    question: Annotated[str, Form(min_length=1, description="User question")],
    text: Annotated[
        str | None,
        Form(description="Raw UTF-8 document text. Optional when uploading a PDF."),
    ] = None,
    file: Annotated[
        UploadFile | None,
        File(description="PDF file to extract text from. Optional when text is provided."),
    ] = None,
    service: QAService = Depends(get_qa_service),
) -> AskResponse:
    """Answer a question using either submitted text or extracted PDF content."""
    return await service.answer_question(question=question, text=text, file=file)
