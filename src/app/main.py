from fastapi import FastAPI, HTTPException, Query
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.app.checks import router as checks_router
from src.app.errors import http_exception_handler, validation_exception_handler
from src.app.jobs import router as jobs_router
from src.app.models import TaskDeleteResponse, TaskRequest, TaskResponse, TaskStatus
from src.app.store import TASKS, new_id

app = FastAPI(title="TaskFlow API", version="1.0.0")
app.include_router(checks_router)
app.include_router(jobs_router)

# Подключаем наши кастомные обработчики ошибок (Пункт 7)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/v1/tasks", response_model=TaskResponse, status_code=201)
def create_task(payload: TaskRequest):
    task = TaskResponse(
        id=new_id(), description=payload.description, status=TaskStatus.NEW
    )

    TASKS[task.id] = task
    
    return task


@app.get("/api/v1/tasks", response_model=list[TaskResponse])
def list_tasks(
    limit: int = Query(default=20, ge=1), offset: int = Query(default=0, ge=0)
):
    active_tasks = [
        task for task in TASKS.values() if task.status != TaskStatus.DELETED
    ]
    return active_tasks[offset : offset + limit]


@app.get("/api/v1/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: int):
    task = TASKS.get(task_id)
    if not task:
        # Здесь сработает наш обработчик и выдаст красивую ошибку
        raise HTTPException(status_code=404, detail="Задача не найдена.")
    return task


@app.patch("/api/v1/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, payload: TaskRequest):
    task = TASKS.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена.")

    if task.status == TaskStatus.DELETED:
        raise HTTPException(status_code=409, detail="Задача уже удалена.")

    task.description = payload.description
    task.status = TaskStatus.EDITED
    return task


@app.delete("/api/v1/tasks/{task_id}", response_model=TaskDeleteResponse)
def delete_task(task_id: int):
    task = TASKS.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена.")

    # ПРАВИЛО ПОВТОРА (Пункт 6)
    if task.status == TaskStatus.DELETED:
        return task

    task.status = TaskStatus.DELETED
    return task
