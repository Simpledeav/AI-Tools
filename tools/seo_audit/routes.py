from flask import Blueprint, render_template, request, jsonify
import traceback
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

seo_audit_bp = Blueprint("seo_audit", __name__, template_folder="../../templates",
                         static_folder="../../static")


@seo_audit_bp.route("/")
def index():
    return render_template("seo_audit/index.html", current_page="seo_audit")


@seo_audit_bp.route("/audit", methods=["POST"])
def audit():
    try:
        data = request.get_json()
        if not data or not data.get("url"):
            return jsonify({"success": False, "error": "Website URL is required"}), 400

        url = data["url"].strip()

        try:
            from tools.seo_audit.analyzer import analyze_seo
        except ImportError:
            try:
                from analyzer import analyze_seo
            except ImportError:
                return jsonify({"success": False, "error": "Analyzer module not available"}), 500

        result = analyze_seo(url)
        return jsonify(result)

    except RuntimeError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": f"Audit failed: {str(e)}"}), 500
