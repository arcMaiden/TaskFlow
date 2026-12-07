# Практическая работа №3. Проверка API на мок-сервере

Чубаров Кирилл Олегович (`Owl170`), дизайнер TaskFlow. Профиль проекта `prb`, код темы `tasks`.

Проверил контракт из второй работы на Prism 5.15.11. В коллекции Postman все запросы используют переменную `baseUrl` со значением `http://127.0.0.1:4010`. Ключ для запросов с авторизацией учебный. [Спецификация](../../openapi/openapi.yaml) · [Коллекция Postman](../../postman/collection.json)

## Запуск

В корне репозитория запусти Prism.

```bash
npx @stoplight/prism-cli@5 mock openapi/openapi.yaml
```

В другом терминале можно запустить всю коллекцию через Newman. В Postman импортируй тот же JSON и запускай запросы по порядку, чтобы подставился ID из ответа на создание.

```bash
npx newman@6 run postman/collection.json
```

## Результаты

| Проверка | Запрос | Ожидал | Получил | Что вернулось |
|---|---|---:|---:|---|
| Доступность API | `GET /health` | 200 | 200 | `status: ok` |
| Создание задачи | `POST /api/v1/tasks` | 201 | 201 | UUID и статус `new` |
| Пропуск обязательного поля | `POST /api/v1/tasks`, тело `{}` | 422 | 422 | `VALIDATION_ERROR` |
| Получение одной задачи | `GET /api/v1/tasks/{task_id}` | 200 | 200 | Пример задачи с этим ID |
| Список с ограничением | `GET /api/v1/tasks?limit=2&offset=0` | 200 | 200 | Страница с одной задачей |
| Изменение задачи | `PATCH /api/v1/tasks/{task_id}` | 200 | 200 | Статус `edited` |
| Удаление задачи | `DELETE /api/v1/tasks/{task_id}` | 200 | 200 | ID и статус `deleted` |
| Повтор удаления | `DELETE /api/v1/tasks/{task_id}` | 200 | 200 | Те же ID и статус `deleted` |
| Попытка изменить удалённую задачу | `PATCH /api/v1/tasks/{task_id}`, `Prefer: code=409` | 409 | 409 | Пример `TASK_DELETED` |
| Запрос без API-ключа | `GET /api/v1/tasks` | 401 | 401 | `UNAUTHORIZED` |

Прошли все 20 проверок в 10 запросах. Prism выдаёт примеры из YAML и проверяет наличие обязательных полей. Совпадение ID в двух ответах на удаление проверяет пример контракта. Хранение задач, сопоставление ключа с владельцем и переходы между статусами нужно проверить на настоящем сервере. Ответ `409` здесь выбран заголовком `Prefer: code=409`. Для прогона на настоящем API поменяй `baseUrl`, укажи действующий `apiKey` и поставь `mockMode` в `false`, тогда коллекция уберёт `Prefer`.

## Два запроса через curl

Команды для PowerShell. Первый запрос вернул `HTTP/1.1 200 OK`, второй `HTTP/1.1 201 Created`.

```powershell
curl.exe --silent --show-error -i http://127.0.0.1:4010/health
'{"description":"Подготовить план спринта"}' | curl.exe --silent --show-error -i -X POST http://127.0.0.1:4010/api/v1/tasks -H 'Content-Type: application/json' -H 'Accept: application/json' -H 'X-API-Key: mock-key-kirill' --data-binary '@-'
```
