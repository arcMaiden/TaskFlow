import uuid

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


# Функция для генерации случайного request_id
def get_request_id():
    return f"req-{uuid.uuid4().hex[:6]}"


# Обработчик для HTTP исключений (404, 409 и т.д.)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    codes = {
        401: "unauthorized",
        403: "forbidden",
        404: "NOT_FOUND",
        409: "DUPLICATE_ID" if request.url.path == "/api/v1/checks" else "TASK_DELETED",
        422: "VALIDATION_ERROR",
        429: "rate_limited",
    }
    code = codes.get(exc.status_code, "ERROR")

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": code,
                "message": exc.detail,
                "request_id": request.state.request_id,
            }
        },
    )


# Обработчик для ошибок валидации Pydantic (422)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Проверьте поля запроса.",
                "request_id": request.state.request_id,
            }
        },
    )
