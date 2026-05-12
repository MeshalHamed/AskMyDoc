from io import BytesIO
import re

import pdfplumber

from app.core.exceptions import PDFParsingError

ARABIC_RE = re.compile(r"[\u0600-\u06ff]")


class PDFParser:
    """Extract UTF-8 text from PDF bytes."""

    def extract_text(self, pdf_bytes: bytes) -> str:
        try:
            with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
                pages = [
                    page.extract_text(x_tolerance=1, y_tolerance=3) or ""
                    for page in pdf.pages
                ]
        except Exception as exc:
            raise PDFParsingError("Could not parse the uploaded PDF file.") from exc

        text = "\n\n".join(page.strip() for page in pages if page.strip()).strip()
        if not text:
            raise PDFParsingError(
                "No readable text was found in the PDF. Scanned PDFs need OCR first."
            )
        return self._normalize_arabic_visual_order(text)

    def _normalize_arabic_visual_order(self, text: str) -> str:
        """Repair common RTL visual-order extraction from Arabic PDFs."""
        normalized_lines = []
        for line in text.splitlines():
            if not ARABIC_RE.search(line):
                normalized_lines.append(line)
                continue

            tokens = line.split()
            normalized_tokens = [
                self._reverse_if_arabic(token) for token in reversed(tokens)
            ]
            normalized_lines.append(" ".join(normalized_tokens))

        return "\n".join(normalized_lines).strip()

    def _reverse_if_arabic(self, token: str) -> str:
        if ARABIC_RE.search(token):
            return token[::-1]
        return token
