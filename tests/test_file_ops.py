from __future__ import annotations

from pathlib import Path

import json

from utils.file_ops import MAX_PREVIEW_LINES, build_preview, try_read_text


def test_try_read_text_missing(tmp_path: Path) -> None:
    missing = tmp_path / "missing.txt"
    success, message = try_read_text(missing)
    assert not success
    assert "Файл не найден" in message


def test_try_read_text_directory(tmp_path: Path) -> None:
    success, message = try_read_text(tmp_path)
    assert not success
    assert "Не файл" in message


def test_build_preview_truncates_lines(tmp_path: Path) -> None:
    content = "\n".join(str(i) for i in range(MAX_PREVIEW_LINES + 10))
    path = tmp_path / "big.txt"
    path.write_text(content, encoding="utf-8")

    success, preview = build_preview(path)
    assert success
    lines = preview.splitlines()
    # Последняя строка — про усечённый вывод
    assert lines[-1].startswith("… (показаны первые")
    assert len(lines) == MAX_PREVIEW_LINES + 1


def test_build_preview_json_pretty(tmp_path: Path) -> None:
    data = {"a": 1, "b": {"c": 2}}
    path = tmp_path / "data.json"
    path.write_text(json.dumps(data), encoding="utf-8")

    success, preview = build_preview(path)
    assert success
    # JSON должен быть многострочным с отступами
    assert "\n" in preview
    assert "  \"a\"" in preview


def test_binary_file_not_displayed(tmp_path: Path) -> None:
    path = tmp_path / "bin.dat"
    # Запишем заведомо не-UTF-8 данные
    path.write_bytes(b"\xff\xfe\x00\x01")

    success, message = build_preview(path)
    assert not success
    assert "Не могу отобразить" in message
