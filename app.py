from pathlib import Path
import os
import subprocess
import sys

from textual.app import App, ComposeResult
from textual.containers import Container
from textual.events import Key
from textual.widgets import DirectoryTree, Footer, Input, Static

from views.explorer import Explorer
from views.preview import Preview
from utils.file_ops import build_preview


class FileExplorerApp(App):
    """Минимальный TUI File Explorer на Textual."""

    CSS = """
    Screen {
        layout: vertical;
    }

    #main {
        layout: horizontal;
    }

    #tree {
        width: 40%;
        border: heavy $secondary;
    }

    #preview {
        width: 60%;
        border: heavy $secondary;
        padding: 1 1;
    }

    .tree--cursor {
        background: $accent;
        color: $text;
    }

    #status {
        height: 1;
        border-top: heavy $secondary;
        content-align: left middle;
    }

    #command {
        height: 1;
    }
    """

    BINDINGS = [
        ("backspace", "go_up", "Up one level"),
        ("/", "focus_filter", "Search"),
        ("d", "delete_file", "Delete"),
        ("r", "rename_file", "Rename"),
        ("c", "copy_path", "Copy path"),
        ("o", "open_external", "Open externally"),
    ]

    def __init__(self, start_path: str | Path | None = None) -> None:
        super().__init__()
        self.start_path = Path(start_path or ".").resolve()
        self._current_path: Path | None = None
        self._pending_delete: Path | None = None
        self._input_mode: str | None = None  # "filter" | "rename" | None

    def compose(self) -> ComposeResult:  # type: ignore[override]
        """Создание виджетов: дерево и окно предпросмотра."""
        with Container(id="main"):
            yield Explorer(self.start_path)
            yield Preview()
        yield Input(placeholder="/ — поиск, r — переименовать", id="command")
        yield Static("", id="status")
        yield Footer()

    def on_mount(self) -> None:
        """Установить фокус на дерево каталогов при старте."""
        tree = self.query_one("#tree", DirectoryTree)
        self.set_focus(tree)
        status = self.query_one("#status", Static)
        status.update("Готово. Используйте стрелки и Enter для выбора файла.")

    def on_directory_tree_file_selected(
        self, event: DirectoryTree.FileSelected
    ) -> None:
        """Обработчик выбора файла в дереве (Enter по файлу)."""
        path = Path(event.path)
        self._current_path = path
        preview = self.query_one("#preview", Preview)
        success, text = build_preview(path)

        if path.suffix.lower() == ".py" and success:
            preview.show_python(text)
        else:
            preview.show_text(text)

        if success:
            self._update_status(path)
        else:
            self._set_status_message(text)

    def action_go_up(self) -> None:
        """Подняться на уровень выше с помощью Backspace.

        Используем стандартное действие дерева: cursor_left.
        Если мы уже на корне, ничего не делаем.
        """
        tree = self.query_one("#tree", DirectoryTree)
        try:
            tree.action_cursor_left()
        except Exception:
            # На всякий случай игнорируем неожиданные ошибки навигации
            return

    def action_focus_filter(self) -> None:
        """Фокус на строку фильтра для ввода подстроки поиска."""

        command = self.query_one("#command", Input)
        self._input_mode = "filter"
        command.value = ""
        command.placeholder = "Фильтр по имени файла (Enter — применить, Esc — очистить)"
        self.set_focus(command)

    def action_delete_file(self) -> None:
        """Удалить текущий файл с подтверждением (клавиша d, затем Y)."""

        if self._current_path is None or not self._current_path.is_file():
            self._set_status_message("Нет выбранного файла для удаления.")
            return

        self._pending_delete = self._current_path
        self._set_status_message(
            f"Удалить {self._current_path.name}? Нажмите Y для подтверждения, Esc для отмены."
        )

    def action_rename_file(self) -> None:
        """Переименовать текущий файл через ввод в строке команд (r)."""

        if self._current_path is None or not self._current_path.is_file():
            self._set_status_message("Нет выбранного файла для переименования.")
            return

        command = self.query_one("#command", Input)
        self._input_mode = "rename"
        command.value = self._current_path.name
        command.placeholder = "Новое имя файла (только имя, без пути)"
        self.set_focus(command)

    def action_copy_path(self) -> None:
        """Показать путь к текущему файлу в статус-баре (клавиша c)."""

        if self._current_path is None:
            self._set_status_message("Нет выбранного файла для копирования пути.")
            return

        self._set_status_message(f"Путь к файлу: {self._current_path}")

    def action_open_external(self) -> None:
        """Открыть текущий файл во внешнем редакторе (клавиша o)."""

        if self._current_path is None or not self._current_path.is_file():
            self._set_status_message("Нет выбранного файла для открытия.")
            return

        path_str = str(self._current_path)
        try:
            if sys.platform.startswith("darwin"):
                subprocess.Popen(["open", path_str])
            elif os.name == "nt":
                os.startfile(path_str)  # type: ignore[attr-defined]
            else:
                subprocess.Popen(["xdg-open", path_str])
            self._set_status_message(f"Открываю во внешнем приложении: {path_str}")
        except Exception as exc:  # noqa: BLE001
            self._set_status_message(f"Не удалось открыть файл: {exc}")

    def on_input_submitted(self, event: Input.Submitted) -> None:  # type: ignore[override]
        """Обработка ввода из строки команд."""

        value = event.value.strip()
        command = event.input

        if self._input_mode == "filter":
            tree = self.query_one("#tree", Explorer)
            tree.set_filter(value)
            if value:
                self._set_status_message(f"Фильтр: {value}")
            else:
                self._set_status_message("Фильтр очищен.")
        elif self._input_mode == "rename" and self._current_path is not None:
            new_name = value or self._current_path.name
            new_path = self._current_path.with_name(new_name)
            try:
                self._current_path.rename(new_path)
            except OSError as exc:
                self._set_status_message(f"Ошибка переименования: {exc}")
            else:
                self._current_path = new_path
                tree = self.query_one("#tree", DirectoryTree)
                tree.reload()
                self._set_status_message(f"Переименовано в: {new_name}")

        self._input_mode = None
        command.value = ""
        command.placeholder = "/ — поиск, r — переименовать"
        tree = self.query_one("#tree", DirectoryTree)
        self.set_focus(tree)

    def on_key(self, event: Key) -> None:  # type: ignore[override]
        """Обработка глобальных клавиш для подтверждения удаления."""

        # Esc в режимах ввода
        if self._input_mode in {"filter", "rename"} and event.key == "escape":
            command = self.query_one("#command", Input)
            command.value = ""
            command.placeholder = "/ — поиск, r — переименовать"
            self._input_mode = None
            tree = self.query_one("#tree", Explorer)
            if self._current_path is None:
                tree.set_filter(None)
            self.set_focus(tree)
            event.stop()
            return

        if self._pending_delete is not None:
            if event.key.lower() == "y":
                path = self._pending_delete
                self._pending_delete = None
                try:
                    path.unlink()
                except OSError as exc:
                    self._set_status_message(f"Ошибка удаления: {exc}")
                else:
                    tree = self.query_one("#tree", DirectoryTree)
                    tree.reload()
                    self._set_status_message(f"Файл удалён: {path.name}")
                event.stop()
                return
            if event.key == "escape":
                self._pending_delete = None
                self._set_status_message("Удаление отменено.")
                event.stop()
                return

        super().on_key(event)

    def _update_status(self, path: Path | None) -> None:
        """Обновить статус-бар информацией о файле."""

        status = self.query_one("#status", Static)
        if path is None:
            status.update("Нет выбранного файла.")
            return

        try:
            size = path.stat().st_size
            size_info = f"{size} байт"
        except OSError:
            size_info = "размер неизвестен"

        status.update(f"{path} | {size_info}")

    def _set_status_message(self, message: str) -> None:
        """Показать текстовое сообщение в статус-баре."""

        status = self.query_one("#status", Static)
        status.update(message)
def main() -> None:
    app = FileExplorerApp()
    app.run()


if __name__ == "__main__":
    main()
