# ПР №6. Клиент TaskFlow

Чубаров Кирилл Олегович (`Owl170`), ДЭ 15-25, профиль `prb`, тема `tasks`.

Из корня проекта запускаю сервер командой `uv run uvicorn src.app.main:app`.
Во втором терминале задаю `API_KEYS` по [инструкции](../../README.md), открываю `uv run python` и выполняю

```python
import os
from src.client.api_client import ApiClient
client = ApiClient("http://127.0.0.1:8000", timeout=5, api_key=os.environ["API_KEYS"].split(",")[0])
task = client.create_task("Подготовить план спринта")
print(client.get_task(task["id"]))
print(client.edit_task(task["id"], "Проверить план"))
```

При создании сервер выдаёт ID и статус `new`. После правки статус меняется на `edited`.
Все три метода возвращают словарь. Таймаут каждого запроса - 5 секунд.
При пустом описании получаю `ApiError` со статусом `422` и кодом `VALIDATION_ERROR`.
При выключенном сервере получаю `ConnectionError` с сообщением «Нет соединения с сервером».
