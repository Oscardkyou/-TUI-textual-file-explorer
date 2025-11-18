from __future__ import annotations

from pathlib import Path
from typing import Iterable

from textual.widgets import DirectoryTree


class Explorer(DirectoryTree):
    """Виджет-обёртка над DirectoryTree для удобства конфигурации."""

    def __init__(self, start_path: str | Path = ".") -> None:
        super().__init__(str(start_path), id="tree")
        self._filter_query: str | None = None

    def set_filter(self, query: str | None) -> None:
        """Устанавливает фильтр по имени файла и перезагружает дерево."""

        self._filter_query = (query or "").strip() or None
        self.reload()

    def filter_paths(self, paths: Iterable[Path]) -> Iterable[Path]:  # type: ignore[override]
        """Фильтрация путей по подстроке в имени файла."""

        if not self._filter_query:
            return paths

        q = self._filter_query.lower()
        return [path for path in paths if q in path.name.lower()]
