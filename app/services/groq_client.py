import json
import re

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from app.core.config import Settings, get_settings
from app.core.exceptions import GroqAPIError


class GroqClient:
    """Adapter around Groq chat models through LangChain's langchain_groq package."""

    def __init__(self, settings: Settings) -> None:
        self._llm = ChatGroq(
            model=settings.groq_model,
            api_key=settings.groq_api_key,
            temperature=0.2,
            timeout=settings.groq_timeout_seconds,
            model_kwargs={"response_format": {"type": "json_object"}},
        )

    async def answer_from_context(self, *, context: str, question: str) -> dict[str, str]:
        system_prompt = (
            "You are AskMyDoc, a careful document question-answering assistant. "
            "Answer only from the provided document. If the document does not contain "
            "the answer, say that the answer is not found in the document. Return valid "
            "JSON only with keys english_answer and arabic_answer. Keep both answers concise."
        )
        user_prompt = (
            "Document:\n"
            f"{context}\n\n"
            "Question:\n"
            f"{question}\n\n"
            "Return JSON in this exact shape:\n"
            '{"english_answer":"...","arabic_answer":"..."}'
        )

        try:
            response = await self._llm.ainvoke(
                [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=user_prompt),
                ]
            )
        except Exception as exc:
            raise GroqAPIError("Groq API request failed.") from exc

        content = str(response.content or "").strip()
        if not content:
            raise GroqAPIError("Groq returned an empty response.")

        parsed = self._parse_json_response(content)
        english_answer = str(parsed.get("english_answer", "")).strip()
        arabic_answer = str(parsed.get("arabic_answer", "")).strip()
        if not english_answer or not arabic_answer:
            raise GroqAPIError("Groq response missed required answers.")

        return {
            "english_answer": english_answer,
            "arabic_answer": arabic_answer,
        }

    def _parse_json_response(self, content: str) -> dict[str, str]:
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", content, flags=re.DOTALL)
            if match is None:
                raise GroqAPIError("Groq returned invalid JSON.")

        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError as exc:
            raise GroqAPIError("Groq returned invalid JSON.") from exc


def get_groq_client() -> GroqClient:
    return GroqClient(get_settings())
