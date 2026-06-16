from flask import Blueprint, render_template, request, jsonify
import traceback
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

resume_ats_bp = Blueprint("resume_ats", __name__, template_folder="../../templates",
                          static_folder="../../static")


@resume_ats_bp.route("/")
def index():
    return render_template("resume_ats/index.html", current_page="resume_ats")


@resume_ats_bp.route("/analyze", methods=["POST"])
def analyze():
    try:
        data = request.get_json()
        if not data or not data.get("resume_text"):
            return jsonify({"success": False, "error": "Resume text is required"}), 400

        try:
            from tools.resume_ats.analyzer import analyze_resume
        except ImportError:
            try:
                from analyzer import analyze_resume
            except ImportError:
                return jsonify({"success": False, "error": "Analyzer module not available"}), 500

        result = analyze_resume(data)
        return jsonify(result)

    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": f"Analysis failed: {str(e)}"}), 500
