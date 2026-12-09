"""strict_detail_type 开关：频道消息 detail_type 语义契约。

默认 False 保持 group；True 时频道消息（area 非空）detail_type=channel，
group_id/channel_id/guild_id/oopz_area_id 字段取值不变；私聊不受影响。
"""

from OopzAdapter.Converter import OopzConverter

from .conftest import make_channel_message


def _convert(raw, strict=None):
    if strict is None:
        converter = OopzConverter()
    else:
        converter = OopzConverter(strict_detail_type=strict)
    return converter.convert(raw, bot_id="bot1")


def test_default_constructor_keeps_group_detail_type():
    ev = _convert(make_channel_message())
    assert ev["type"] == "message"
    assert ev["detail_type"] == "group"


def test_strict_false_keeps_group_detail_type():
    ev = _convert(make_channel_message(), strict=False)
    assert ev["detail_type"] == "group"


def test_strict_true_channel_detail_type():
    ev = _convert(make_channel_message(), strict=True)
    assert ev["type"] == "message"
    assert ev["detail_type"] == "channel"
    assert ev["group_id"] == "C1"
    assert ev["channel_id"] == "C1"
    assert ev["guild_id"] == "A1"
    assert ev["oopz_area_id"] == "A1"


def test_strict_true_private_unaffected():
    raw = make_channel_message(area="", channel="S1", extra={"target": "u1"})
    raw["event"] = 7
    ev = _convert(raw, strict=True)
    assert ev["detail_type"] == "private"
    assert "group_id" not in ev
    assert "channel_id" not in ev


def test_config_field_default_false():
    from dataclasses import fields

    from OopzAdapter.Core import OopzGlobalConfig

    assert OopzGlobalConfig().strict_detail_type is False
    meta = {f.name: f.metadata for f in fields(OopzGlobalConfig)}
    assert meta["strict_detail_type"]["description"]["i18n"] == "oopz_adapter.strict_detail_type"


def test_i18n_key_registered():
    from OopzAdapter.Core import OopzAdapter

    key = OopzAdapter.I18nClass.strict_detail_type
    assert key.translations["zh-CN"]
    assert key.translations["en"]