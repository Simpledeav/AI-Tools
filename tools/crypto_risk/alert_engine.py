"""
Crypto Alert Engine
Detects market events and generates alerts based on real-time Orion data.
"""

import time
import threading
import math
from collections import defaultdict


class AlertEngine:
    """Simple alert engine that tracks state changes and fires alerts."""

    def __init__(self):
        self._previous_state = {}  # asset -> previous snapshot
        self._alerts = defaultdict(list)  # asset -> list of active alerts
        self._thresholds = {
            "price_change_1h": 3.0,      # %
            "price_change_24h": 10.0,    # %
            "funding_rate_spike": 0.001,  # absolute change
            "volume_surge_1h": 100.0,    # % increase
            "oi_drop_1h": 5.0,           # %
            "volatility_spike": 0.15,    # volatility value
        }
        self._user_thresholds = {}  # overrides from frontend

    def set_threshold(self, key: str, value: float):
        """Override a threshold from user settings."""
        self._user_thresholds[key] = value

    def get_thresholds(self) -> dict:
        """Get all thresholds (default + user overrides)."""
        t = dict(self._thresholds)
        t.update(self._user_thresholds)
        return t

    def process_tickers(self, tickers: list) -> dict:
        """
        Process a list of normalized ticker data and generate alerts.
        Returns a dict of asset -> list of alert objects.
        """
        alerts = {}
        now = time.time()

        for t in tickers:
            asset = t.get("asset", "")
            if not asset:
                continue

            asset_alerts = []
            prev = self._previous_state.get(asset, {})

            # Price alerts
            prev_price = prev.get("price", t.get("price", 0))
            curr_price = t.get("price", 0)
            if prev_price > 0 and curr_price > 0:
                # 1h change
                chg_1h = t.get("change_1h", 0)
                threshold_1h = self.get_thresholds()["price_change_1h"]
                if abs(chg_1h) >= threshold_1h:
                    direction = "🚀" if chg_1h > 0 else "📉"
                    prev_chg = prev.get("change_1h", 0)
                    if abs(chg_1h - prev_chg) > 1.0:  # avoid dupes
                        asset_alerts.append({
                            "type": "price_surge" if chg_1h > 0 else "price_drop",
                            "severity": "warning" if abs(chg_1h) >= threshold_1h * 2 else "info",
                            "message": f"{direction} {asset} moved {chg_1h:+.2f}% in 1h (threshold: {threshold_1h}%)",
                            "value": round(chg_1h, 2),
                            "timestamp": now
                        })

                # 24h change
                chg_24h = t.get("change_24h", 0)
                threshold_24h = self.get_thresholds()["price_change_24h"]
                if abs(chg_24h) >= threshold_24h:
                    prev_chg24 = prev.get("change_24h", 0)
                    if abs(chg_24h - prev_chg24) > 2.0:
                        direction = "🚀" if chg_24h > 0 else "📉"
                        asset_alerts.append({
                            "type": "major_move_24h",
                            "severity": "critical" if abs(chg_24h) >= threshold_24h * 2 else "warning",
                            "message": f"{direction} {asset} moved {chg_24h:+.2f}% in 24h",
                            "value": round(chg_24h, 2),
                            "timestamp": now
                        })

            # Funding rate alerts
            fr = t.get("funding_rate", 0)
            prev_fr = prev.get("funding_rate", fr)
            fr_threshold = self.get_thresholds()["funding_rate_spike"]
            if prev_fr != 0 and abs(fr - prev_fr) > fr_threshold:
                direction = "🟢" if fr > 0 else "🔴"
                asset_alerts.append({
                    "type": "funding_spike",
                    "severity": "warning" if abs(fr) > 0.001 else "info",
                    "message": f"{direction} {asset} funding rate spiked to {fr:.6f} (was {prev_fr:.6f})",
                    "value": round(fr, 6),
                    "timestamp": now
                })

            # Volume surge alerts
            vol_1h = t.get("volume_1h", 0)
            prev_vol = prev.get("volume_1h", 0)
            vol_threshold = self.get_thresholds()["volume_surge_1h"]
            if prev_vol > 0 and vol_1h > prev_vol:
                vol_change = ((vol_1h - prev_vol) / prev_vol) * 100
                if vol_change >= vol_threshold:
                    asset_alerts.append({
                        "type": "volume_surge",
                        "severity": "warning",
                        "message": f"📊 {asset} volume surged {vol_change:+.0f}% in 1h",
                        "value": round(vol_change, 0),
                        "timestamp": now
                    })

            # OI change alerts
            oi_chg = t.get("oi_change_1h", 0)
            oi_threshold = self.get_thresholds()["oi_drop_1h"]
            if abs(oi_chg) >= oi_threshold:
                direction = "📈" if oi_chg > 0 else "📉"
                asset_alerts.append({
                    "type": "oi_move",
                    "severity": "info",
                    "message": f"{direction} {asset} OI changed {oi_chg:+.2f}% in 1h",
                    "value": round(oi_chg, 2),
                    "timestamp": now
                })

            # Volatility alerts
            vol_24h = t.get("volatility_24h", 0)
            vol_thresh = self.get_thresholds()["volatility_spike"]
            if vol_24h >= vol_thresh:
                prev_vol24 = prev.get("volatility_24h", 0)
                if vol_24h > prev_vol24 * 1.5:
                    asset_alerts.append({
                        "type": "volatility_spike",
                        "severity": "warning",
                        "message": f"🌊 {asset} volatility spiked to {vol_24h:.2%} (24h)",
                        "value": round(vol_24h, 4),
                        "timestamp": now
                    })

            # Update state
            self._previous_state[asset] = t

            if asset_alerts:
                # Keep only the last 10 alerts per asset
                existing = self._alerts[asset]
                self._alerts[asset] = (existing + asset_alerts)[-10:]
                alerts[asset] = self._alerts[asset]

        return alerts

    def get_active_alerts(self, asset: str = None, since: float = 0) -> list:
        """Get active alerts, optionally filtered by asset and time."""
        if asset:
            return [a for a in self._alerts.get(asset, []) if a.get("timestamp", 0) >= since]
        all_alerts = []
        for asset_alerts in self._alerts.values():
            all_alerts.extend([a for a in asset_alerts if a.get("timestamp", 0) >= since])
        return sorted(all_alerts, key=lambda x: x.get("timestamp", 0), reverse=True)[:50]

    def clear_alerts(self, asset: str = None):
        """Clear alerts for an asset or all assets."""
        if asset:
            self._alerts[asset] = []
        else:
            self._alerts.clear()


# Global singleton
alert_engine = AlertEngine()
