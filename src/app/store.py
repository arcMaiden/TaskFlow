from .models import TaskResponse

# Хранилище задач в памяти: словарь, где ключ — ID, значение — задача
TASKS: dict[int, tuple[int, TaskResponse]] = {}
# Счетчик для выдачи новых ID
NEXT_ID: int = 1


def new_id() -> int:
    global NEXT_ID
    current_id = NEXT_ID
    NEXT_ID += 1
    return current_id
