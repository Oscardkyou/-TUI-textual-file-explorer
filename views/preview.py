from textual.widgets import Log
from rich.syntax import Syntax


class Preview(Log):
    """Простое окно предпросмотра текста."""

    def __init__(self) -> None:
        super().__init__(id="preview", highlight=True)

    def show_text(self, text: str) -> None:
        self.clear()
        self.write(text)

    def show_python(self, code: str) -> None:
        self.clear()
        syntax = Syntax(code, "python", theme="ansi_dark", word_wrap=False)
        self.write(syntax)
