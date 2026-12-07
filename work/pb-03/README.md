# ПР №3. Проверка API на Prism

Чубаров Кирилл Олегович (`Owl170`), дизайнер, профиль `prb`.

Запуск из корня проекта.

```bash
npx @stoplight/prism-cli@5 mock openapi/openapi.yaml
```

В [коллекции Postman](../../postman/collection.json) адрес задан переменной `baseUrl`. Запросы запускаются по порядку, ID берётся из ответа на создание.

| Проверка | Ожидал | Получил |
|---|---:|---:|
| Доступность API | 200 | 200 |
| Создание задачи | 201 | 201 |
| Создание без `description` | 422 | 422 |
| Удаление задачи | 200 | 200 |
| Повтор удаления по тому же ID | 200 | 200 |
| Изменение удалённой задачи с `Prefer: code=409` | 409 | 409 |
| Запрос без API-ключа | 401 | 401 |

Prism возвращает примеры. Хранение задач, права владельцев и повторное удаление нужно проверить на настоящем сервере.

Два запроса повторил через `curl`. Ответы `200 OK` и `201 Created`.

```powershell
curl.exe --silent --show-error -i http://127.0.0.1:4010/health
'{"description":"Подготовить план спринта"}' | curl.exe --silent --show-error -i -X POST http://127.0.0.1:4010/api/v1/tasks -H 'Content-Type: application/json' -H 'Accept: application/json' -H 'X-API-Key: mock-key-kirill' --data-binary '@-'
```
