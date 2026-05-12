from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Base exception for expected application errors."""

    status_code = status.HTTP_400_BAD_REQUEST
    code = "app_error"

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class InvalidInputError(AppError):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    code = "invalid_input"


class PDFParsingError(AppError):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    code = "pdf_parsing_failed"


class GroqAPIError(AppError):
    status_code = status.HTTP_502_BAD_GATEWAY
    code = "groq_api_error"


def register_exception_handlers(app: FastAPI) -> None:
    """Register JSON error handlers with stable response shapes."""

    @app.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message}},
        )

    @app.exception_handler(Exception)
    async def unhandled_error_handler(_: Request, __: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": {
                    "code": "internal_server_error",
                    "message": "Unexpected server error.",
                }
            },
        )
