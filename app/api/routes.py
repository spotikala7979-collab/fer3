from __future__ import annotations

from fastapi import APIRouter
from app.core.config import app_settings, radar_settings, store_settings
from app.core.store import radar_store

router = APIRouter()


@router.get("/api/radar")
def get_radar():
    return radar_store.status()


@router.get("/api/config")
def get_public_config():
    return {
        "app_name": app_settings.app_name,
        "store": {"backend": store_settings.backend},
        "radar": {
            "tri_window": radar_settings.tri_window,
            "long_window": radar_settings.long_window,
            "fast_strike_chg": radar_settings.fast_strike_chg,
            "min_chg_3m": radar_settings.min_chg_3m,
            "poll_seconds": radar_settings.poll_seconds,
        },
    }


@router.get("/health")
def health():
    return {"ok": True}
