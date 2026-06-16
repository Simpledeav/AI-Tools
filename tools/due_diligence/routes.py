from flask import Blueprint, render_template, request, jsonify
import traceback
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

due_diligence_bp = Blueprint("due_diligence", __name__, template_folder="../../templates",
                              static_folder="../../static")


@due_diligence_bp.route("/")
def index():
    return render_template("due_diligence/index.html", current_page="due_diligence")


@due_diligence_bp.route("/analyze", methods=["POST"])
def analyze():
    """
    POST /due-diligence/analyze
    Accepts JSON with startup data, returns analyzed report.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No data provided"}), 400

        # Validate required fields
        required = ["company_name"]
        for field in required:
            if field not in data or not data[field]:
                return jsonify({
                    "success": False,
                    "error": f"Missing required field: {field}"
                }), 400

        # Import analyzer (lazy import to avoid loading model at startup)
        try:
            from tools.due_diligence.analyzer import analyze_startup
        except ImportError:
            # Fallback: try relative import
            try:
                from analyzer import analyze_startup
            except ImportError:
                return jsonify({
                    "success": False,
                    "error": "Analyzer module not available"
                }), 500

        # Run analysis
        result = analyze_startup(data)
        return jsonify(result)

    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except RuntimeError as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": f"Analysis failed: {str(e)}"}), 500
