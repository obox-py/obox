"""安装态诊断：日志落盘与扩展目录缺失的提示键。"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from obox.app import LOGGER, configure_logging

ROOT = Path(__file__).resolve().parent.parent


def _reset_handlers(before: list[logging.Handler]) -> None:
    root = logging.getLogger()
    for handler in list(root.handlers):
        if handler not in before:
            root.removeHandler(handler)


def test_logging_writes_to_data_dir(tmp_path: Path) -> None:
    root = logging.getLogger()
    before = list(root.handlers)
    try:
        path = configure_logging(tmp_path)
        LOGGER.info("probe program_dir=%s", "C:/Program Files/obox")
        for handler in root.handlers:
            handler.flush()
        assert path == tmp_path / "logs" / "obox.log"
        text = path.read_text(encoding="utf-8")
        assert "probe program_dir=C:/Program Files/obox" in text
    finally:
        _reset_handlers(before)


def test_logging_is_idempotent(tmp_path: Path) -> None:
    root = logging.getLogger()
    before = list(root.handlers)
    try:
        configure_logging(tmp_path)
        configure_logging(tmp_path)
        target = str(tmp_path / "logs" / "obox.log")
        matched = [
            handler
            for handler in root.handlers
            if getattr(handler, "baseFilename", "") == target
        ]
        assert len(matched) == 1
    finally:
        _reset_handlers(before)


def test_missing_extension_notice_covers_four_languages() -> None:
    data = json.loads((ROOT / "obox" / "i18n.json").read_text(encoding="utf-8"))
    entry = data["notify.extensions.missing"]
    assert set(entry) == {"zh-CN", "zh-HK", "zh-TW", "en-US"}
    assert all(entry.values())
