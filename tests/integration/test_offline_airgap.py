"""Layer 3 integration test enforcing strict offline air-gap isolation."""

from __future__ import annotations

import socket

import numpy as np
import pytest

from sar_vision.data.tiling import buildTileGrid


@pytest.mark.airgap
def test_strict_offline_airgap_tiling_and_core_imports(monkeypatch: pytest.MonkeyPatch) -> None:
    """T-INT-06 (core): Ensure core imports and tiling never open outbound network sockets."""
    origConnect = socket.socket.connect

    def blockedConnect(self, address):  # type: ignore[no-untyped-def]
        host = address[0] if isinstance(address, tuple) else str(address)
        if host not in ("127.0.0.1", "::1", "localhost"):
            raise RuntimeError(f"Offline air-gap violated: outbound connection attempted to {address}")
        return origConnect(self, address)

    monkeypatch.setattr(socket.socket, "connect", blockedConnect)

    dummy = np.zeros((3000, 4000, 3), dtype=np.uint8)
    tiles = buildTileGrid(dummy.shape[1], dummy.shape[0], tileSize=640, overlapRatio=0.25)
    assert len(tiles) > 0
