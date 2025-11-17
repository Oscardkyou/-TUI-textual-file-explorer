from textual.widgets import Log


class Preview(Log):
    """Простое окно предпросмотра текста."""

    def __init__(self) -> None:
        super().__init__(id="preview", highlight=False)
