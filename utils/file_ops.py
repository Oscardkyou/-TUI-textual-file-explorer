from __future__ import annotations

from pathlib import Path
from typing import Tuple


TEXT_EXTENSIONS = {".txt", ".md", ".py", ".json"}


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
        return False, "Не могу показать этот файл"

    try:
        with path.open("r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        return True, content
    except OSError as exc:
        return False, f"Ошибка при чтении файла: {exc}"
