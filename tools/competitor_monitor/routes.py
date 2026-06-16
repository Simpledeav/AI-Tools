from flask import Blueprint, render_template, request, jsonify
import traceback
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

competitor_monitor_bp = Blueprint("competitor_monitor", __name__, template_folder="../../templates",
                                  static_folder="../../static")


@competitor_monitor_bp.route("/")
def index():
    return render_template("competitor_monitor/index.html", current_page="competitor_monitor")


@competitor_monitor_bp.route("/analyze", methods=["POST"])
def analyze():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No data provided"}), 400

        my_company = data.get("my_company", {})
        if not my_company or not my_company.get("name"):
            return jsonify({"success": False, "error": "Company name is required"}), 400

        competitors = data.get("competitors", [])
        if not competitors or len(competitors) == 0:
            return jsonify({"success": False, "error": "At least one competitor is required"}), 400

        try:
            from tools.competitor_monitor.analyzer import analyze_competitors
        except ImportError:
            try:
                from analyzer import analyze_competitors
            except ImportError:
                return jsonify({"success": False, "error": "Analyzer module not available"}), 500

        result = analyze_competitors(data)
        return jsonify(result)

    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": f"Analysis failed: {str(e)}"}), 500
