from flask import Blueprint, render_template, request, jsonify
import traceback
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

pitch_analyzer_bp = Blueprint("pitch_analyzer", __name__, template_folder="../../templates",
                              static_folder="../../static")


@pitch_analyzer_bp.route("/")
def index():
    return render_template("pitch_analyzer/index.html", current_page="pitch_analyzer")


@pitch_analyzer_bp.route("/analyze", methods=["POST"])
def analyze():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No data provided"}), 400

        if not data.get("company_name") and not data.get("problem"):
            return jsonify({"success": False, "error": "Company name or problem statement is required"}), 400

        try:
            from tools.pitch_analyzer.analyzer import analyze_pitch
        except ImportError:
            try:
                from analyzer import analyze_pitch
            except ImportError:
                return jsonify({"success": False, "error": "Analyzer module not available"}), 500

        result = analyze_pitch(data)
        return jsonify(result)

    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": f"Analysis failed: {str(e)}"}), 500
