from __future__ import annotations

from pathlib import Path
from typing import Tuple

import json


TEXT_EXTENSIONS = {".txt", ".md", ".py", ".json"}

MAX_PREVIEW_LINES = 200


def _looks_like_text(path: Path, max_bytes: int = 4096) -> bool:
    """Проверяет, похоже ли содержимое файла на текст UTF-8.

    Читает первые max_bytes байт и пытается декодировать их как UTF-8.
    Если декодирование не удалось, считаем файл бинарным.
    """
    try:
        with path.open("rb") as f:
            chunk = f.read(max_bytes)
    except OSError:
        # Если даже прочитать не можем, считать бинарным не обязательно,
        # но выше по стеку мы отобразим сообщение об ошибке.
        return False

    try:
        chunk.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def try_read_text(path: Path | str) -> Tuple[bool, str]:
    """Пытается прочитать файл как текст UTF-8.

    Возвращает кортеж (success, text_or_message):
    - success = True и текст содержимого файла, если всё хорошо;
    - success = False и сообщение об ошибке/невозможности просмотра,
      если файл нельзя безопасно показать.
    """
    path = Path(path)

    if not path.exists():
        return False, f"Файл не найден: {path}"

    if not path.is_file():
        return False, f"Не файл: {path}"

    # Если расширение явно текстовое, пробуем читать как UTF-8 сразу
    # Иначе дополнительно проверяем первые байты.
    ext = path.suffix.lower()
    if ext not in TEXT_EXTENSIONS and not _looks_like_text(path):
        return False, "Не могу отобразить"

    try:
        with path.open("r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        return True, content
    except OSError as exc:
        return False, f"Ошибка при чтении файла: {exc}"


def build_preview(path: Path | str, max_lines: int = MAX_PREVIEW_LINES) -> Tuple[bool, str]:
    """Готовит текст для предпросмотра файла.

    - Ограничивает вывод первыми ``max_lines`` строк.
    - Для ``.json`` пытается красиво отформатировать JSON (indent=2).
    - Для бинарных / недоступных файлов возвращает текст сообщения об ошибке.
    """

    success, raw = try_read_text(path)
    if not success:
        return False, raw

    preview_text = raw
    path_obj = Path(path)
    ext = path_obj.suffix.lower()

    if ext == ".json":
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            # Если это невалидный JSON, просто покажем как есть.
            pass
        else:
            preview_text = json.dumps(
                data,
                ensure_ascii=False,
                indent=2,
            )

    lines = preview_text.splitlines()
    truncated = len(lines) > max_lines
    if truncated:
        lines = lines[:max_lines]

    result = "\n".join(lines)
    if truncated:
        result += f"\n\n… (показаны первые {max_lines} строк)"

    return True, result
