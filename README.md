# TaskFlow API

REST API для управления задачами на FastAPI. Нужны Python 3.15 и uv.

| Тема | Статус | Материалы |
|---|---|---|
| tasks | готово к защите | [Схема](project/architecture.md) · [Защита](project/defense.md) |

## Локальный запуск

Из корня проекта в PowerShell задайте учебные значения для Фёдора и Кирилла и запустите сервер.

```powershell
$env:API_KEYS="dev-key-fedor,dev-key-kirill"
$env:WEBHOOK_SECRET="demo-signature"
uv sync
uv run uvicorn src.app.main:app
```

## Docker и тесты

В PowerShell задайте обе переменные из примера выше. Вместо локального запуска Uvicorn выполните из корня проекта

```powershell
docker compose up --build
```

Для тестов в отдельном терминале выполните `uv sync`, затем `uv run pytest`. В активированном окружении проекта достаточно команды `pytest`. Тесты используют FastAPI TestClient и свои учебные ключи.

[Swagger](http://127.0.0.1:8000/docs) и [коллекция Postman](postman/collection.json). В Postman задайте `apiKey` и `otherKey` для двух разных пользователей. Ключ передаётся в `X-API-Key`. Для проверки доступности откройте [health](http://127.0.0.1:8000/health).

По умолчанию `WEBHOOK_URL` указывает на учебный приёмник `http://127.0.0.1:8000/webhook`. Подпись задаётся через `WEBHOOK_SECRET`.

Задачи, партии и счётчики хранятся в памяти одного процесса и пропадают при перезапуске.
