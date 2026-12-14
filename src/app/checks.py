import warnings
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1")
DATA = Path(__file__).resolve().parents[2] / "data"
RULE = "unique-task-id-1"


class TableRequest(BaseModel):
    filename: str


def check_table(filename: str):
    if (
        len(filename) > 255
        or not filename.endswith(".csv")
        or any(c in filename for c in "/\\:\0")
    ):
        raise HTTPException(422, "Нужно имя CSV из папки data.")
    path = DATA / filename
    if not path.is_file() or path.is_symlink():
        raise HTTPException(404, "Файл не найден.")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", pd.errors.ParserWarning)
            table = pd.read_csv(path, dtype=str, keep_default_na=False, index_col=False)
    except OSError, ValueError, pd.errors.ParserWarning:
        raise HTTPException(422, "Пустой или повреждённый CSV.") from None

    if table.empty or not {"id", "description"} <= set(table.columns):
        raise HTTPException(422, "Нужны строки с id и description.")
    ids = table["id"].str.strip()
    if (
        not ids.str.fullmatch("[1-9][0-9]*").all()
        or table["description"].str.strip().eq("").any()
    ):
        raise HTTPException(422, "Нужны положительный ID и описание в каждой строке.")

    duplicates = ids.duplicated()
    return {
        "rule_version": RULE,
        "accepted": int((~duplicates).sum()),
        "rejected": int(duplicates.sum()),
        "reason": "Повтор ID" if duplicates.any() else "",
    }


@router.post("/checks")
def check(payload: TableRequest):
    result = check_table(payload.filename)
    if result["rejected"]:
        raise HTTPException(409, result["reason"])
    return result
