# AskMyDoc

AskMyDoc is a production-ready FastAPI backend for document question answering. It accepts raw UTF-8 text or an uploaded PDF, extracts PDF text automatically, asks Groq through `langchain_groq`, and returns concise answers in English and Arabic.

## Project structure

```text
AskMyDoc/
  app/
    api/
      routes.py
    core/
      config.py
      exceptions.py
    schemas/
      qa.py
    services/
      groq_client.py
      pdf_parser.py
      qa_service.py
    main.py
  .env.example
  requirements.txt
  README.md
```

## Tech stack

- Python 3.11+
- FastAPI
- Uvicorn
- Groq API
- LangChain `langchain_groq`
- pdfplumber
- Pydantic Settings

## Setup

```bash
cd AskMyDoc
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set your real `GROQ_API_KEY`.

## Run

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open the interactive docs:

```text
http://localhost:8000/docs
```

## API

### Health check

```http
GET /api/v1/health
```

Response:

```json
{
  "status": "ok"
}
```

### Ask using text

```bash
curl -X POST "http://localhost:8000/api/v1/ask" ^
  -F "question=What is the refund period?" ^
  -F "text=Customers can request a refund within 30 days of purchase."
```

Response:

```json
{
  "question": "What is the refund period?",
  "english_answer": "Customers can request a refund within 30 days of purchase.",
  "arabic_answer": "يمكن للعملاء طلب استرداد الأموال خلال 30 يوما من الشراء.",
  "source_type": "text"
}
```

### Ask using a PDF

```bash
curl -X POST "http://localhost:8000/api/v1/ask" ^
  -F "question=Summarize the payment terms." ^
  -F "file=@contract.pdf;type=application/pdf"
```

Response:

```json
{
  "question": "Summarize the payment terms.",
  "english_answer": "The payment terms are summarized based only on the uploaded PDF.",
  "arabic_answer": "تم تلخيص شروط الدفع بناء على ملف PDF المرفوع فقط.",
  "source_type": "pdf"
}
```

## Error format

```json
{
  "error": {
    "code": "invalid_input",
    "message": "Provide document text or upload a PDF file."
  }
}
```

## Notes

- Arabic is handled as UTF-8 end to end by FastAPI, Pydantic, and JSON responses.
- Scanned PDFs need OCR before upload because `pdfplumber` extracts embedded text, not image-only text.
- Long documents are truncated with `MAX_CONTEXT_CHARS` to keep requests bounded.
