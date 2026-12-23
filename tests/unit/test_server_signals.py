"""A stdio server must stop on SIGTERM/SIGINT (no uvicorn is there to handle them)."""

from __future__ import annotations

import signal
import sys
from typing import Any

import pytest

import server
from ucsc_link.server_manager import UnifiedServerManager


async def _installed(monkeypatch: pytest.MonkeyPatch, transport: str) -> dict[int, Any]:
    installed: dict[int, Any] = {}

    async def run(self: UnifiedServerManager, **_: object) -> None:
        return None

    monkeypatch.setattr(signal, "signal", installed.__setitem__)
    monkeypatch.setattr(UnifiedServerManager, "start_stdio_server", run)
    monkeypatch.setattr(UnifiedServerManager, "start_unified_server", run)
    monkeypatch.setattr(server.settings, "transport", transport)
    monkeypatch.setattr(sys, "argv", ["server.py", "--transport", transport])
    await server._run()
    return installed


async def test_stdio_keeps_the_default_signal_actions(monkeypatch: pytest.MonkeyPatch) -> None:
    assert await _installed(monkeypatch, "stdio") == {signal.SIGINT: signal.SIG_DFL}


async def test_uvicorn_transports_request_a_graceful_stop(monkeypatch: pytest.MonkeyPatch) -> None:
    installed = await _installed(monkeypatch, "unified")
    assert set(installed) == {signal.SIGINT, signal.SIGTERM}
    assert all(callable(handler) for handler in installed.values())
    assert signal.SIG_DFL not in installed.values()
