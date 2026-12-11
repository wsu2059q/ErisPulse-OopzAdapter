"""异常路径：WS 断线退避/下载超时失败响应/坏帧跳过的留痕与软降级（离线桩）。"""

import asyncio
import logging
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from OopzAdapter import Core as oopz_core

from .conftest import RestStub, make_adapter


@pytest.mark.asyncio
async def test_ws_disconnect_warns_and_backs_off(private_key_pem, monkeypatch, caplog):
    """断线：连接异常记 warning 并按类常量退避重试，不崩溃。"""
    a = make_adapter(private_key_pem)
    a.logger = logging.getLogger("oopz.test.ws")
    a._is_running = True
    a.emit_meta = AsyncMock()
    a._ensure_session = AsyncMock(side_effect=ConnectionError("stub reset"))
    sleeps = []

    async def fake_sleep(seconds):
        sleeps.append(seconds)
        if len(sleeps) >= 2:
            a._is_running = False

    monkeypatch.setattr(oopz_core.asyncio, "sleep", fake_sleep)
    with caplog.at_level(logging.DEBUG):
        await asyncio.wait_for(a._ws_loop("main", a._accounts_data["main"]), timeout=2)

    assert sleeps == [a.RECONNECT_BASE_DELAY, a.RECONNECT_BASE_DELAY * 2]
    assert sum(r.levelno == logging.WARNING and "连接异常" in r.message for r in caplog.records) >= 2
    assert not any(r.levelno >= logging.ERROR for r in caplog.records)


@pytest.mark.asyncio
async def test_get_file_timeout_returns_failed_response(private_key_pem, monkeypatch, caplog):
    """超时：附件下载超时返回失败响应（33001）并 warning 留痕。"""
    a = make_adapter(private_key_pem)
    a.logger = logging.getLogger("oopz.test.api")
    a._rest["main"] = RestStub()

    async def timeout_get(url, **kwargs):
        raise TimeoutError("stub download timeout")

    monkeypatch.setattr(oopz_core, "client", SimpleNamespace(get=timeout_get))
    with caplog.at_level(logging.DEBUG):
        resp = await a.call_api("get_file", file_id="https://stub.invalid/f.png")

    assert resp["status"] == "failed"
    assert resp["retcode"] == 33001
    assert any(r.levelno == logging.WARNING and "网络异常" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_bad_ws_frame_skipped_with_debug(private_key_pem, caplog):
    """坏响应：非 JSON 帧 debug 留痕后跳过，不崩溃不分发。"""
    a = make_adapter(private_key_pem)
    a.logger = logging.getLogger("oopz.test.frame")
    a.adapter.emit = AsyncMock()
    with caplog.at_level(logging.DEBUG):
        await a._handle_ws_frame("main", "p1", b"not-json{{{")
        await a._handle_ws_frame("main", "p1", "[1,2,3]")

    assert any("无法解析的 WS 帧" in r.message for r in caplog.records)
    a.adapter.emit.assert_not_awaited()


@pytest.mark.asyncio
async def test_shutdown_close_failure_logs_debug(private_key_pem, caplog):
    """清理路径：关闭期 ws.close 失败 debug 留痕，shutdown 不抛出。"""
    a = make_adapter(private_key_pem)
    a.logger = logging.getLogger("oopz.test.shutdown")
    a.emit_meta = AsyncMock()

    class _BrokenWS:
        closed = False

        async def close(self):
            raise OSError("stub close broken")

    a._ws_conns["main"] = _BrokenWS()
    with caplog.at_level(logging.DEBUG):
        await a.shutdown()

    assert any("关闭 WebSocket 失败" in r.message for r in caplog.records)
    assert a._ws_conns == {}