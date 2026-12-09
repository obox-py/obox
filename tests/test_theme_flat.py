"""主题扁平化：圆角与描边各只有一个来源，界面不留投影。"""

from __future__ import annotations

import importlib
from pathlib import Path

import pytest
from obox.qt import QColor, QLabel

from obox.ui import palette
from obox.ui.builder import Builder
from obox.ui.parser import parse_fragment
from obox.ui.registry import ComponentRegistry
from tests.fake_provider import build_provider

ROOT = Path(__file__).resolve().parent.parent
THEMES = ("light", "dark")


def _theme(name: str):
    return importlib.import_module(f"theme.{name}.theme")


def _build(html: str):
    provider = build_provider()
    registry = ComponentRegistry()
    builder = Builder("demo.obox", registry, provider.component_types)
    return builder.build(parse_fragment(html)), registry


@pytest.mark.parametrize("name", THEMES)
def test_theme_has_no_input_border(name: str) -> None:
    module = _theme(name)
    assert "INPUT_BORDER" not in module.PALETTE
    assert not hasattr(module, "INPUT_BORDER")


@pytest.mark.parametrize("name", THEMES)
def test_theme_radius_is_single_token(name: str) -> None:
    module = _theme(name)
    assert module.RADIUS_CONTROL == 2
    assert module.RADIUS_CARD == 2
    assert module.PALETTE["RADIUS_CONTROL"] == module.PALETTE["RADIUS_CARD"]


@pytest.mark.parametrize("name", THEMES)
def test_theme_has_one_static_border_color(name: str) -> None:
    module = _theme(name)
    assert module.CARD_BORDER == module.LINE


@pytest.mark.parametrize("name", THEMES)
def test_stylesheet_radii_come_from_tokens(name: str) -> None:
    text = (ROOT / "theme" / name / "styles.qss").read_text(encoding="utf-8")
    assert "{{INPUT_BORDER}}" not in text
    radii = [line.strip() for line in text.splitlines() if line.strip().startswith("border-radius:")]
    assert radii
    for line in radii:
        assert "{{RADIUS_CONTROL}}" in line or "{{RADIUS_CARD}}" in line


def test_host_palette_has_no_input_border() -> None:
    assert "INPUT_BORDER" not in palette.DEFAULTS


@pytest.mark.parametrize("module", ("obox/ui/main_window.py", "obox/ui/app_window.py"))
def test_window_does_not_request_dwm_shadow(module: str) -> None:
    text = (ROOT / module).read_text(encoding="utf-8")
    assert "DwmExtendFrameIntoClientArea" not in text
    assert "DWMWCP_DONOTROUND" in text


def _luminance(value: str) -> float:
    color = QColor(value)
    channels = [color.redF(), color.greenF(), color.blueF()]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast(first: str, second: str) -> float:
    high, low = max(_luminance(first), _luminance(second)), min(_luminance(first), _luminance(second))
    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize("name", THEMES)
def test_semantic_colors_stay_soft(name: str) -> None:
    module = _theme(name)
    for key in ("ACCENT", "DANGER", "SUCCESS", "WARNING"):
        assert QColor(getattr(module, key)).saturation() <= 160


@pytest.mark.parametrize("name", THEMES)
def test_white_text_stays_readable_on_accent(name: str) -> None:
    module = _theme(name)
    floor = 4.5 if name == "light" else 3.0
    assert _contrast(module.ACCENT, "#ffffff") >= floor
    assert _contrast(module.DANGER, "#ffffff") >= floor


def test_alert_label_has_no_shadow(qapp) -> None:
    root, registry = _build(
        '<Alert id="a" type="info" position="top" offset="24" text="信息" />'
    )
    root.resize(600, 400)
    alert = registry.lookup("demo.obox", "a")
    labels = alert.widget.findChildren(QLabel)
    assert labels
    assert all(label.graphicsEffect() is None for label in labels)


def test_card_hover_uses_fill_not_border(qapp) -> None:
    root, registry = _build('<Card id="free"><Text id="t" text="内容" /></Card>')
    root.resize(400, 200)
    root.show()
    qapp.processEvents()
    card = registry.lookup("demo.obox", "free").widget
    spot = (card.width() - 6, card.height() - 6)
    idle = QColor.fromRgba(card.grab().toImage().pixel(*spot)).name()
    card.underMouse = lambda: True
    hovered = QColor.fromRgba(card.grab().toImage().pixel(*spot)).name()
    assert idle == "#ffffff"
    assert hovered == "#f7f8fa"
