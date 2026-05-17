"""State backends for live collectors.

The app can run with an in-memory store for local/single-process use or a Redis
store for the v3 architecture where API, radar worker, and whale worker run as
separate processes.
"""

from __future__ import annotations

import json
import threading
import time
from collections import defaultdict, deque
from datetime import datetime
from typing import Any, Deque, Protocol

from app.core.config import radar_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class RadarStoreProtocol(Protocol):
    backend_name: str

    def check_resets(self) -> None: ...
    def mark_heartbeat(self, total_pairs: int) -> None: ...
    def mark_error(self, message: str) -> None: ...
    def add_tick(self, symbol: str, ts: float, price: float, quote_volume: float) -> None: ...
    def history_snapshot(self, symbol: str) -> list[tuple[float, float, float]]: ...
    def add_signal(
        self,
        *,
        symbol: str,
        price: float,
        chg_main: float,
        chg_ref: float,
        volume: float,
        signal_type: str,
        mode: str,
        cooldown_seconds: int,
    ) -> bool: ...
    def status(self) -> dict[str, Any]: ...
    def health(self) -> dict[str, Any]: ...


def _radar_signal_payload(
    sym_clean: str,
    price: float,
    chg_main: float,
    chg_ref: float,
    volume: float,
    signal_type: str,
    mode: str,
    snap_p: int,
    snap_d: int,
) -> dict[str, Any]:
    return {
        "time": datetime.now().strftime("%H:%M:%S"),
        "symbol": sym_clean,
        "price": f"{price:.4f}" if price < 1 else f"{price:.2f}",
        "chg": round(chg_main, 4),
        "ref": round(chg_ref, 4),
        "vol": round(volume, 2),
        "type": signal_type,
        "mode": mode,
        "snap_p": snap_p,
        "snap_d": snap_d,
    }


class RadarStore:
    backend_name = "memory"

    def __init__(self, max_signals: int = 100, max_history: int = 1200) -> None:
        self.history: dict[str, Deque[tuple[float, float, float]]] = defaultdict(lambda: deque(maxlen=max_history))
        self.signals: Deque[dict[str, Any]] = deque(maxlen=max_signals)
        self.stats_hourly: dict[str, dict[str, int]] = {}
        self.stats_4h: dict[str, dict[str, int]] = {}
        self.last_signal_ts: dict[tuple[str, str, str], float] = {}
        self.lock = threading.RLock()
        self.last_heartbeat = 0.0
        self.total_pairs = 0
        self.last_error: str | None = None
        self.last_reset_hour = datetime.now().hour
        self.last_reset_4h_block = datetime.now().hour // 4

    def check_resets(self) -> None:
        now = datetime.now()
        if now.hour != self.last_reset_hour:
            self.stats_hourly.clear()
            self.last_reset_hour = now.hour
        if (now.hour // 4) != self.last_reset_4h_block:
            self.stats_4h.clear()
            self.last_reset_4h_block = now.hour // 4

    def mark_heartbeat(self, total_pairs: int) -> None:
        with self.lock:
            self.check_resets()
            self.last_heartbeat = time.time()
            self.total_pairs = total_pairs
            self.last_error = None

    def mark_error(self, message: str) -> None:
        with self.lock:
            self.last_error = message

    def add_tick(self, symbol: str, ts: float, price: float, quote_volume: float) -> None:
        with self.lock:
            self.history[symbol].append((ts, price, quote_volume))

    def history_snapshot(self, symbol: str) -> list[tuple[float, float, float]]:
        with self.lock:
            return list(self.history[symbol])

    def add_signal(
        self,
        *,
        symbol: str,
        price: float,
        chg_main: float,
        chg_ref: float,
        volume: float,
        signal_type: str,
        mode: str,
        cooldown_seconds: int,
    ) -> bool:
        now = time.time()
        sym_clean = symbol.replace("USDT", "")
        key = (sym_clean, signal_type, mode)
        with self.lock:
            last_ts = self.last_signal_ts.get(key, 0.0)
            if now - last_ts < cooldown_seconds:
                return False
            self.last_signal_ts[key] = now

            self.stats_hourly.setdefault(sym_clean, {"PUMP": 0, "DUMP": 0})
            self.stats_hourly[sym_clean][signal_type] += 1
            self.stats_4h.setdefault(sym_clean, {"PUMP": 0, "DUMP": 0})
            self.stats_4h[sym_clean][signal_type] += 1

            self.signals.appendleft(
                _radar_signal_payload(sym_clean, price, chg_main, chg_ref, volume, signal_type, mode,
                                      self.stats_4h[sym_clean]["PUMP"], self.stats_4h[sym_clean]["DUMP"])
            )
            return True

    def status(self) -> dict[str, Any]:
        now = time.time()
        with self.lock:
            top = sorted(
                self.stats_hourly.items(),
                key=lambda x: x[1].get("PUMP", 0) + x[1].get("DUMP", 0),
                reverse=True,
            )[:5]
            return {
                "live": (now - self.last_heartbeat) < 15,
                "backend": self.backend_name,
                "last_heartbeat": self.last_heartbeat,
                "total_pairs": self.total_pairs,
                "signals": list(self.signals),
                "top_activity": [
                    {"symbol": sym, "pump": cnt.get("PUMP", 0), "dump": cnt.get("DUMP", 0)}
                    for sym, cnt in top
                ],
                "last_error": self.last_error,
            }

    def health(self) -> dict[str, Any]:
        return {"backend": self.backend_name, "ok": True}


radar_store = RadarStore(
    max_signals=radar_settings.max_display_rows,
    max_history=radar_settings.max_history,
)
