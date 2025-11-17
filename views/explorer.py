from __future__ import annotations

from pathlib import Path

from textual.widgets import DirectoryTree


class Explorer(DirectoryTree):
    """Виджет-обёртка над DirectoryTree для удобства конфигурации."""

    def __init__(self, start_path: str | Path = ".") -> None:
        super().__init__(str(start_path), id="tree")
