# ПР №2. OpenAPI TaskFlow

Чубаров Кирилл Олегович (`Owl170`), дизайнер, профиль `prb`.

[Паспорт проекта](https://github.com/vertogradskii/TaskFlow/issues/1) · [OpenAPI 3.0.3](../../openapi/openapi.yaml)

| Операция | Вход | Успех | Ошибки |
|---|---|---|---|
| `GET /health` | Ничего | 200 | 503 |
| `POST /api/v1/tasks` | `description` | 201 | 401, 422 |
| `GET /api/v1/tasks` | `limit`, `offset` по желанию | 200 | 401, 422 |
| `GET /api/v1/tasks/{id}` | ID | 200 | 401, 403, 404, 422 |
| `PATCH /api/v1/tasks/{id}` | ID и `description` | 200 | 401, 403, 404, 409, 422 |
| `DELETE /api/v1/tasks/{id}` | ID | 200 | 401, 403, 404, 422 |

Сервер выдаёт каждой новой задаче числовой ID. Повторный `DELETE` по тому же ID возвращает `200` и статус `deleted`. `PATCH` для удалённой задачи возвращает `409`.

Ключ `X-API-Key` определяет владельца. В списке только его неудалённые задачи. По умолчанию `limit=20`, `offset=0`. Единый ответ об ошибке содержит `error.code`, `error.message` и `error.request_id`.

Будущие вебхуки `task.created`, `task.edited` и `task.deleted` передают событие и ID задачи. Заголовок подписи `X-Webhook-Signature`.

В `/api/v1` можно добавить необязательное поле ответа. Для смены типа ID или удаления поля, которым пользуются клиенты, нужен `/api/v2`.

Проверил в Swagger Editor: отображаются все 6 операций. [Проверки на Prism](../pb-03/README.md)
