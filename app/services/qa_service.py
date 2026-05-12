import asyncio

from fastapi import Depends, UploadFile

from app.core.config import Settings, get_settings
from app.core.exceptions import InvalidInputError
from app.schemas.qa import AskResponse
from app.services.groq_client import GroqClient, get_groq_client
from app.services.pdf_parser import PDFParser


class QAService:
    """Coordinates input validation, PDF extraction, and answer generation."""

    def __init__(
        self,
        settings: Settings,
        groq_client: GroqClient,
        pdf_parser: PDFParser,
    ) -> None:
        self._settings = settings
        self._groq_client = groq_client
        self._pdf_parser = pdf_parser

    async def answer_question(
        self,
        *,
        question: str,
        text: str | None,
        file: UploadFile | None,
    ) -> AskResponse:
        clean_question = question.strip()
        if not clean_question:
            raise InvalidInputError("Question cannot be empty.")

        document_text, source_type = await self._load_document_text(text=text, file=file)
        document_text = document_text.strip()
        if not document_text:
            raise InvalidInputError("Document text cannot be empty.")

        context = document_text[: self._settings.max_context_chars]
        answer = await self._groq_client.answer_from_context(
            context=context,
            question=clean_question,
        )

        return AskResponse(
            question=clean_question,
            english_answer=answer["english_answer"],
            arabic_answer=answer["arabic_answer"],
            source_type=source_type,
        )

    async def _load_document_text(
        self,
        *,
        text: str | None,
        file: UploadFile | None,
    ) -> tuple[str, str]:
        if text and text.strip() and file is not None:
            raise InvalidInputError("Provide either text or a PDF file, not both.")

        if text and text.strip():
            return text, "text"

        if file is None:
            raise InvalidInputError("Provide document text or upload a PDF file.")

        if file.content_type not in {"application/pdf", "application/x-pdf"}:
            raise InvalidInputError("Uploaded file must be a PDF.")

        pdf_bytes = await file.read()
        max_bytes = self._settings.max_pdf_size_mb * 1024 * 1024
        if len(pdf_bytes) > max_bytes:
            raise InvalidInputError(
                f"PDF file exceeds {self._settings.max_pdf_size_mb} MB limit."
            )

        text_from_pdf = await asyncio.to_thread(self._pdf_parser.extract_text, pdf_bytes)
        return text_from_pdf, "pdf"


def get_qa_service(
    settings: Settings = Depends(get_settings),
    groq_client: GroqClient = Depends(get_groq_client),
) -> QAService:
    return QAService(
        settings=settings,
        groq_client=groq_client,
        pdf_parser=PDFParser(),
    )
