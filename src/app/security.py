import logging
import os
from collections import defaultdict, deque
from time import monotonic

import httpx
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

keys = {key: i for i, key in enumerate(os.getenv("API_KEYS", "").split(",")) if key}
signature = os.getenv("WEBHOOK_SECRET")
webhook_url = os.getenv("WEBHOOK_URL", "http://127.0.0.1:8000/webhook")
header = APIKeyHeader(name="X-API-Key", auto_error=False)
writes = defaultdict(deque)
logger = logging.getLogger("uvicorn.error")


def owner(key: str = Security(header)):
    if key not in keys:
        raise HTTPException(401, "Нужен ключ API.")
    return keys[key]


def check_limit(user: int):
    now = monotonic()
    history = writes[user]
    while history and history[0] <= now - 60:
        history.popleft()
    if len(history) >= 10:
        raise HTTPException(429, "Не больше 10 изменений за минуту.")
    history.append(now)


def notify(event: str, task_id: int):
    if not signature:
        logger.warning("Не задана подпись вебхука")
        return
    try:
        response = httpx.post(
            webhook_url,
            json={"event": event, "task_id": task_id},
            headers={"X-Webhook-Signature": signature},
            timeout=2,
            trust_env=False,
        )
        response.raise_for_status()
    except httpx.HTTPError:
        logger.warning("Не удалось передать %s для задачи %s", event, task_id)
