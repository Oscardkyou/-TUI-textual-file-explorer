from pathlib import Path

from textual.app import App, ComposeResult
from textual.widgets import DirectoryTree

from views.explorer import Explorer
from views.preview import Preview
from utils.file_ops import try_read_text


class FileExplorerApp(App):
    """Минимальный TUI File Explorer на Textual."""

    CSS = """
    Screen {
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
    """

    BINDINGS = [
        ("backspace", "go_up", "Up one level"),
    ]

    def __init__(self, start_path: str | Path | None = None) -> None:
        super().__init__()
        self.start_path = Path(start_path or ".").resolve()

    def compose(self) -> ComposeResult:  # type: ignore[override]
        """Создание виджетов: дерево и окно предпросмотра."""
        yield Explorer(self.start_path)
        yield Preview()

    def on_mount(self) -> None:
        """Установить фокус на дерево каталогов при старте."""
        tree = self.query_one("#tree", DirectoryTree)
        self.set_focus(tree)

    def on_directory_tree_file_selected(
        self, event: DirectoryTree.FileSelected
    ) -> None:
        """Обработчик выбора файла в дереве (Enter по файлу)."""
        path = event.path
        preview = self.query_one("#preview", Preview)
        preview.clear()

        success, text = try_read_text(path)
        if success:
            preview.write(text)
        else:
            preview.write(text)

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


if __name__ == "__main__":
    app = FileExplorerApp()
    app.run()
