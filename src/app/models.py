from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# Допустимые статусы задачи согласно OpenAPI
class TaskStatus(str, Enum):
    NEW = "new"
    EDITED = "edited"
    DELETED = "deleted"


# То, что клиент присылает при создании и изменении (только описание)
class TaskRequest(BaseModel):
    # pattern=r'\S' означает, что строка не может состоять только из пробелов
    description: str = Field(..., pattern=r"\S")

    # additionalProperties: false в OpenAPI
    model_config = ConfigDict(extra="forbid")


# То, что сервер возвращает клиенту
class TaskResponse(BaseModel):
    id: int = Field(..., ge=1)
    description: str
    status: TaskStatus


# Ответ при удалении
class TaskDeleteResponse(BaseModel):
    id: int
    status: TaskStatus = TaskStatus.DELETED


class Webhook(BaseModel):
    event: Literal["task.created", "task.edited", "task.deleted"]
    task_id: int
