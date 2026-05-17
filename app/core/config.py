from __future__ import annotations

import os
from functools import lru_cache
from typing import Callable, Literal, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


def _get_env(name: str, default: T, cast: Callable[[str], T]) -> T:
    raw = os.getenv(name)
    if raw is None or raw == "":
        return default
    try:
        return cast(raw)
    except Exception:
        return default


def _get_bool(name: str, default: bool) -> bool:
    return _get_env(name, default, lambda value: value.strip().lower() in {"1", "true", "yes", "on"})


def _get_float(name: str, default: float) -> float:
    return _get_env(name, default, float)


def _get_int(name: str, default: int) -> int:
    return _get_env(name, default, int)


def _get_list(name: str, default: list[str]) -> list[str]:
    raw = os.getenv(name)
    if not raw:
        return default
    return [item.strip().lower() for item in raw.split(",") if item.strip()]


class AppSettings(BaseModel):
    app_name: str = Field(default_factory=lambda: os.getenv("APP_NAME", "Fero Radar"))
    debug: bool = Field(default_factory=lambda: _get_bool("APP_DEBUG", False))
    cors_origins: list[str] = Field(default_factory=lambda: _get_list("CORS_ORIGINS", ["*"]))
    log_level: str = Field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO").upper())


class StoreSettings(BaseModel):
    backend: Literal["memory"] = "memory"


class RadarSettings(BaseModel):
    min_vol_3m: float = Field(default_factory=lambda: _get_float("RADAR_MIN_VOL_3M", 100000))
    min_chg_3m: float = Field(default_factory=lambda: _get_float("RADAR_MIN_CHG_3M", 1.1))
    confirm_chg_15m: float = Field(default_factory=lambda: _get_float("RADAR_CONFIRM_CHG_15M", 2.5))
    fast_strike_chg: float = Field(default_factory=lambda: _get_float("RADAR_FAST_STRIKE_CHG", 1.5))
    fast_strike_min_vol_1m: float = Field(default_factory=lambda: _get_float("RADAR_FAST_STRIKE_MIN_VOL_1M", 50000))
    tri_window: int = Field(default_factory=lambda: _get_int("RADAR_TRI_WINDOW", 180))
    long_window: int = Field(default_factory=lambda: _get_int("RADAR_LONG_WINDOW", 900))
    max_display_rows: int = Field(default_factory=lambda: _get_int("RADAR_MAX_DISPLAY_ROWS", 100))
    signal_cooldown_seconds: int = Field(default_factory=lambda: _get_int("RADAR_SIGNAL_COOLDOWN_SECONDS", 20))
    poll_seconds: float = Field(default_factory=lambda: _get_float("RADAR_POLL_SECONDS", 1.0))
    max_history: int = Field(default_factory=lambda: _get_int("RADAR_MAX_HISTORY", 1200))


@lru_cache(maxsize=1)
def get_app_settings() -> AppSettings:
    return AppSettings()


@lru_cache(maxsize=1)
def get_store_settings() -> StoreSettings:
    return StoreSettings()


@lru_cache(maxsize=1)
def get_radar_settings() -> RadarSettings:
    return RadarSettings()


app_settings = get_app_settings()
store_settings = get_store_settings()
radar_settings = get_radar_settings()
