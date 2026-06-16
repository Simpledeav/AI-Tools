from flask import Blueprint, render_template, request, jsonify
import traceback
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

crypto_risk_bp = Blueprint("crypto_risk", __name__, template_folder="../../templates",
                           static_folder="../../static")


@crypto_risk_bp.route("/")
def index():
    return render_template("crypto_risk/index.html", current_page="crypto_risk")


@crypto_risk_bp.route("/analyze", methods=["POST"])
def analyze():
    """
    POST /crypto-risk/analyze
    Accepts JSON with crypto asset data, returns risk analysis.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No data provided"}), 400

        if not data.get("asset_name"):
            return jsonify({"success": False, "error": "Asset name is required"}), 400

        try:
            from tools.crypto_risk.analyzer import analyze_crypto
        except ImportError:
            try:
                from analyzer import analyze_crypto
            except ImportError:
                return jsonify({"success": False, "error": "Analyzer module not available"}), 500

        # Inject live data if available (enriches the analysis)
        try:
            from tools.crypto_risk.orion_service import get_ticker
            ticker = get_ticker(data.get("ticker", ""))
            if ticker:
                data["_live_price"] = ticker.get("price", 0)
                data["_live_volume_24h"] = ticker.get("volume_24h", 0)
                data["_live_funding_rate"] = ticker.get("funding_rate", 0)
                data["_live_oi"] = ticker.get("open_interest", 0)
                data["_live_mcap"] = ticker.get("mcap", 0)
                data["_live_high_24h"] = ticker.get("high_24h", 0)
                data["_live_low_24h"] = ticker.get("low_24h", 0)
        except Exception:
            pass

        result = analyze_crypto(data)
        return jsonify(result)

    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": f"Analysis failed: {str(e)}"}), 500


@crypto_risk_bp.route("/live-data", methods=["GET"])
def live_data():
    """
    GET /crypto-risk/live-data
    Returns real-time market data from Orion Terminal (proxied server-side).
    The Orion API URL is NEVER exposed to the frontend.
    Poll every 5 seconds from the client.
    """
    try:
        from tools.crypto_risk.orion_service import fetch_live_data, get_asset_list
        data = fetch_live_data()

        # Also get alerts for the response
        try:
            from tools.crypto_risk.alert_engine import alert_engine
            tickers = data.get("tickers", [])
            alerts = alert_engine.process_tickers(tickers)
            data["alerts"] = alerts
            data["thresholds"] = alert_engine.get_thresholds()
        except Exception:
            data["alerts"] = {}

        return jsonify(data)

    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e), "tickers": []}), 500


@crypto_risk_bp.route("/alerts", methods=["GET"])
def get_alerts():
    """
    GET /crypto-risk/alerts
    Returns active alerts. Supports ?asset=ETH&since=1234567890
    """
    try:
        from tools.crypto_risk.alert_engine import alert_engine
        asset = request.args.get("asset")
        since = request.args.get("since", 0, type=float)
        alerts = alert_engine.get_active_alerts(asset=asset, since=since)
        return jsonify({"success": True, "alerts": alerts})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@crypto_risk_bp.route("/alerts/clear", methods=["POST"])
def clear_alerts():
    """
    POST /crypto-risk/alerts/clear
    Clear alerts. Optional JSON body: {"asset": "ETH"}
    """
    try:
        from tools.crypto_risk.alert_engine import alert_engine
        data = request.get_json() or {}
        alert_engine.clear_alerts(asset=data.get("asset"))
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@crypto_risk_bp.route("/thresholds", methods=["POST"])
def set_thresholds():
    """
    POST /crypto-risk/thresholds
    Set alert thresholds. Body: {"price_change_1h": 5.0, ...}
    """
    try:
        from tools.crypto_risk.alert_engine import alert_engine
        data = request.get_json() or {}
        for key, value in data.items():
            if key in alert_engine.get_thresholds():
                alert_engine.set_threshold(key, float(value))
        return jsonify({"success": True, "thresholds": alert_engine.get_thresholds()})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
