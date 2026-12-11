"""首屏渲染时，数据绑定里的 i18n 占位符必须被替换。"""

from __future__ import annotations

from obox.qt import QLabel

from obox.i18n import I18nRegistry
from obox.ui.builder import Builder
from obox.ui.components import COMPONENT_TYPES
from obox.ui.parser import parse_fragment
from obox.ui.registry import ComponentRegistry
from obox.ui.template import ViewHandle

OWNER = "ext.test"
FRAGMENT = """
<Div id="list">
  <Text id="status-{{item.id}}" text="{{item.status}}" o-for="item in items" />
</Div>
"""


def _registry() -> I18nRegistry:
    i18n = I18nRegistry("zh-CN")
    i18n.register(OWNER, "manage.status.active", {"zh-CN": "活动", "en-US": "Active"})
    i18n.register(OWNER, "manage.origin.source", {"zh-CN": "源码", "en-US": "Source"})
    return i18n


def _build(i18n: I18nRegistry, item: dict[str, str]):
    builder = Builder(
        OWNER,
        ComponentRegistry(),
        COMPONENT_TYPES,
        None,
        None,
        data={"items": [item]},
        translator=lambda text: i18n.translate(text, OWNER),
    )
    return builder.build(parse_fragment(FRAGMENT))


def test_binding_value_is_translated_on_first_render(qapp) -> None:
    root = _build(_registry(), {"id": "app", "status": "{{i18n.manage.status.active}}"})
    label = root.findChild(QLabel, "status-app")
    assert label is not None
    assert label.text() == "活动"


def test_binding_value_keeps_unknown_placeholder(qapp) -> None:
    root = _build(_registry(), {"id": "app", "status": "{{i18n.manage.status.missing}}"})
    label = root.findChild(QLabel, "status-app")
    assert label is not None
    assert label.text() == "{{i18n.manage.status.missing}}"


def test_binding_text_with_suffix_is_translated(qapp) -> None:
    root = _build(_registry(), {"id": "app", "status": "obox · {{i18n.manage.origin.source}}"})
    label = root.findChild(QLabel, "status-app")
    assert label is not None
    assert label.text() == "obox · 源码"


def test_region_rebuild_translates_new_bindings(qapp) -> None:
    """视图数据后到：o-for 区域重建出来的绑定也要翻译。"""
    i18n = _registry()
    builder = Builder(
        OWNER,
        ComponentRegistry(),
        COMPONENT_TYPES,
        None,
        None,
        data={"items": []},
        translator=lambda text: i18n.translate(text, OWNER),
    )
    root = builder.build(parse_fragment(FRAGMENT))
    handle = ViewHandle(builder, root, builder.data)
    handle.attach(builder.bindings, builder.regions)
    handle.set_data({"items": [{"id": "app", "status": "{{i18n.manage.status.active}}"}]})
    label = root.findChild(QLabel, "status-app")
    assert label is not None
    assert label.text() == "活动"
