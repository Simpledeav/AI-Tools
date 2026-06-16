from flask import Blueprint, render_template, request, jsonify
import traceback
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

company_intel_bp = Blueprint("company_intel", __name__, template_folder="../../templates",
                             static_folder="../../static")


@company_intel_bp.route("/")
def index():
    return render_template("company_intel/index.html", current_page="company_intel")


@company_intel_bp.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json()
        if not data or not data.get("company_name"):
            return jsonify({"success": False, "error": "Company name is required"}), 400

        try:
            from tools.company_intel.analyzer import generate_report
        except ImportError:
            try:
                from analyzer import generate_report
            except ImportError:
                return jsonify({"success": False, "error": "Analyzer module not available"}), 500

        result = generate_report(data)
        return jsonify(result)

    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": f"Generation failed: {str(e)}"}), 500
