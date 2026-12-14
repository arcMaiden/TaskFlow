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
    # Определяем код ошибки по статусу
    if exc.status_code == 404:
        code = "NOT_FOUND"
    elif exc.status_code == 409:
        code = "DUPLICATE_ID" if exc.detail == "Повтор ID" else "TASK_DELETED"
    elif exc.status_code == 422:
        code = "VALIDATION_ERROR"
    else:
        code = {401: "unauthorized", 403: "forbidden", 429: "rate_limited"}.get(exc.status_code, "ERROR")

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
