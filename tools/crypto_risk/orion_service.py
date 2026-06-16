"""
Orion Terminal Live Data Service
Server-side proxy for Orion Terminal screener API.
The API endpoint URL is NEVER exposed to the frontend.
"""

import urllib.request
import urllib.error
import ssl
import json
import time
import threading
from typing import Optional

# ─── Configuration ─────────────────────────────────────────────────────
# The Orion Terminal endpoint is kept server-side only
ORION_API_URL = "https://screener.orionterminal.com/api/screener"

# Cache for live data to avoid hammering the API on every request
_cache: dict = {
    "data": None,
    "timestamp": 0,
    "ttl": 5  # seconds
}

_lock = threading.Lock()


def fetch_live_data(force_refresh: bool = False) -> dict:
    """
    Fetch live crypto data from Orion Terminal via server-side proxy.
    Caches results for `_cache['ttl']` seconds to avoid rate limits.
    The Orion API URL is never exposed to the client.
    """
    global _cache

    now = time.time()
    # Return cached data if still fresh
    if not force_refresh and _cache["data"] and (now - _cache["timestamp"]) < _cache["ttl"]:
        return _cache["data"]

    with _lock:
        # Double-check after acquiring lock
        if not force_refresh and _cache["data"] and (now - _cache["timestamp"]) < _cache["ttl"]:
            return _cache["data"]

        try:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE

            req = urllib.request.Request(
                ORION_API_URL,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    "Accept": "application/json",
                    "Accept-Language": "en-US,en;q=0.5",
                }
            )

            start = time.time()
            resp = urllib.request.urlopen(req, timeout=10, context=ctx)
            raw = resp.read().decode("utf-8", errors="replace")
            elapsed = int((time.time() - start) * 1000)

            data = json.loads(raw)

            _cache["data"] = {
                "success": True,
                "tickers": _normalize_tickers(data.get("tickers", [])),
                "fetch_time_ms": elapsed,
                "timestamp": int(time.time() * 1000)
            }
            _cache["timestamp"] = time.time()

        except urllib.error.HTTPError as e:
            _cache["data"] = {"success": False, "error": f"HTTP {e.code}", "tickers": []}
        except urllib.error.URLError as e:
            _cache["data"] = {"success": False, "error": f"Connection failed: {e.reason}", "tickers": []}
        except json.JSONDecodeError:
            _cache["data"] = {"success": False, "error": "Invalid JSON response", "tickers": []}
        except Exception as e:
            _cache["data"] = {"success": False, "error": str(e), "tickers": []}

        _cache["timestamp"] = time.time()

    return _cache["data"]


def _normalize_tickers(tickers: list) -> list:
    """Normalize ticker data from Orion Terminal into a clean structure."""
    normalized = []
    for t in tickers:
        try:
            entry = {
                "symbol": t.get("symbol", ""),
                "asset": t.get("baseAsset", ""),
                "price": t.get("price", 0),
                "index_price": t.get("indexPrice", 0),
                "mark_price": t.get("markPrice", 0),
                "open_interest": t.get("openInterest", 0),
                "open_interest_usd": t.get("openInterestUsd", 0),
                "funding_rate": t.get("fundingRate", 0),
                "next_funding_time": t.get("nextFundingTime", 0),
                "high_24h": t.get("high24h", 0),
                "low_24h": t.get("low24h", 0),
                "mcap": t.get("mcap", 0),
                "change_5m": _safe_float(t, "tf5m", "changePercent"),
                "change_1h": _safe_float(t, "tf1h", "changePercent"),
                "change_4h": _safe_float(t, "tf4h", "changePercent"),
                "change_24h": _safe_float(t, "tf1d", "changePercent"),
                "volume_5m": _safe_float(t, "tf5m", "volume"),
                "volume_1h": _safe_float(t, "tf1h", "volume"),
                "volume_4h": _safe_float(t, "tf4h", "volume"),
                "volume_24h": _safe_float(t, "tf1d", "volume"),
                "volatility_1h": _safe_float(t, "tf1h", "volatility"),
                "volatility_24h": _safe_float(t, "tf1d", "volatility"),
                "vdelta_1h": _safe_float(t, "tf1h", "vdelta"),
                "oi_change_1h": _safe_float(t, "tf1h", "oiChange"),
                "volume_change_1h": _safe_float(t, "tf1h", "volumeChange"),
                "btc_correlation_1h": _safe_float(t, "tf1h", "btcCorrelation"),
                "trades_1h": _safe_float(t, "tf1h", "trades"),
            }
            normalized.append(entry)
        except Exception:
            continue
    return normalized


def _safe_float(obj: dict, *keys) -> float:
    """Safely extract nested float value."""
    try:
        val = obj
        for k in keys:
            val = val.get(k, 0)
        return float(val) if val else 0.0
    except (TypeError, ValueError):
        return 0.0


def get_ticker(asset: str) -> Optional[dict]:
    """Get live data for a specific asset by baseAsset name (e.g., 'BTC', 'ETH')."""
    data = fetch_live_data()
    if not data.get("success"):
        return None

    asset_upper = asset.upper()
    for t in data.get("tickers", []):
        if t.get("asset", "").upper() == asset_upper:
            return t
    return None


def get_asset_list() -> list:
    """Get list of all available assets with basic info."""
    data = fetch_live_data()
    if not data.get("success"):
        return []
    return [
        {
            "symbol": t.get("symbol", ""),
            "asset": t.get("asset", ""),
            "price": t.get("price", 0),
            "change_24h": t.get("change_24h", 0)
        }
        for t in data.get("tickers", [])
    ]
