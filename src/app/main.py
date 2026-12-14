from fastapi import (
    BackgroundTasks,
    Depends,
    FastAPI,
    Header,
    HTTPException,
    Query,
    Request,
)
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.app import security
from src.app.checks import router as checks_router
from src.app.errors import (
    get_request_id,
    http_exception_handler,
    validation_exception_handler,
)
from src.app.jobs import router as jobs_router
from src.app.models import (
    TaskDeleteResponse,
    TaskRequest,
    TaskResponse,
    TaskStatus,
    Webhook,
)
from src.app.security import check_limit, notify, owner
from src.app.store import TASKS, new_id

app = FastAPI(title="TaskFlow API", version="1.0.0")
app.include_router(checks_router, dependencies=[Depends(owner)])
app.include_router(jobs_router)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:3000"],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["X-API-Key", "Content-Type"],
)


@app.middleware("http")
async def log_request(request: Request, call_next):
    request.state.request_id = get_request_id()
    response = await call_next(request)
    security.logger.info(
        "%s %s %s", request.state.request_id, request.url.path, response.status_code
    )
    return response


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/webhook")
def receive_webhook(payload: Webhook, x_webhook_signature: str = Header(default="")):
    if not security.signature or x_webhook_signature != security.signature:
        raise HTTPException(401, "Неверная подпись.")
    return {"event": payload.event, "task_id": payload.task_id}


def owned_task(task_id, user):
    if task_id not in TASKS:
        raise HTTPException(404, "Задача не найдена.")
    author, task = TASKS[task_id]
    if author != user:
        raise HTTPException(403, "Нет доступа к задаче.")
    return task


@app.post("/api/v1/tasks", response_model=TaskResponse, status_code=201)
async def create_task(
    payload: TaskRequest, background: BackgroundTasks, user: int = Depends(owner)
):
    check_limit(user)
    task = TaskResponse(
        id=new_id(), description=payload.description, status=TaskStatus.NEW
    )
    TASKS[task.id] = (user, task)
    background.add_task(notify, "task.created", task.id)
    return task


@app.get("/api/v1/tasks", response_model=list[TaskResponse])
async def list_tasks(
    limit: int = Query(default=20, ge=1),
    offset: int = Query(default=0, ge=0),
    user: int = Depends(owner),
):
    active_tasks = [
        task
        for author, task in TASKS.values()
        if author == user and task.status != TaskStatus.DELETED
    ]
    return active_tasks[offset : offset + limit]


@app.get("/api/v1/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, user: int = Depends(owner)):
    return owned_task(task_id, user)


@app.patch("/api/v1/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    payload: TaskRequest,
    background: BackgroundTasks,
    user: int = Depends(owner),
):
    task = owned_task(task_id, user)
    if task.status == TaskStatus.DELETED:
        raise HTTPException(409, "Задача уже удалена.")
    if task.status == TaskStatus.EDITED and task.description == payload.description:
        return task

    check_limit(user)
    task.description = payload.description
    task.status = TaskStatus.EDITED
    background.add_task(notify, "task.edited", task_id)
    return task


@app.delete("/api/v1/tasks/{task_id}", response_model=TaskDeleteResponse)
async def delete_task(
    task_id: int, background: BackgroundTasks, user: int = Depends(owner)
):
    task = owned_task(task_id, user)
    if task.status == TaskStatus.DELETED:
        return task

    check_limit(user)
    task.status = TaskStatus.DELETED
    background.add_task(notify, "task.deleted", task_id)
    return task
