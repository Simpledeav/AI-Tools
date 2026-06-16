from flask import Blueprint, render_template, request, jsonify
import traceback
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

forex_sentiment_bp = Blueprint("forex_sentiment", __name__, template_folder="../../templates",
                                static_folder="../../static")


@forex_sentiment_bp.route("/")
def index():
    return render_template("forex_sentiment/index.html", current_page="forex_sentiment")


@forex_sentiment_bp.route("/analyze", methods=["POST"])
def analyze():
    """
    POST /forex-sentiment/analyze
    Accepts JSON with pairs, market context, and analysis preferences.
    Returns sentiment analysis with trade signals.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No data provided"}), 400

        # Validate pairs
        pairs = data.get("pairs", [])
        if isinstance(pairs, str):
            pairs = [p.strip() for p in pairs.split(",") if p.strip()]

        if not pairs:
            return jsonify({"success": False, "error": "At least one currency pair is required"}), 400

        # Import analyzer
        try:
            from tools.forex_sentiment.analyzer import analyze_sentiment
        except ImportError:
            try:
                from analyzer import analyze_sentiment
            except ImportError:
                return jsonify({"success": False, "error": "Analyzer module not available"}), 500

        result = analyze_sentiment(data)
        return jsonify(result)

    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": f"Analysis failed: {str(e)}"}), 500
