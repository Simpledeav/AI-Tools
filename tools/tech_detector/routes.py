from flask import Blueprint, render_template, request, jsonify
import traceback
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

tech_detector_bp = Blueprint("tech_detector", __name__, template_folder="../../templates",
                             static_folder="../../static")


@tech_detector_bp.route("/")
def index():
    return render_template("tech_detector/index.html", current_page="tech_detector")


@tech_detector_bp.route("/detect", methods=["POST"])
def detect():
    try:
        data = request.get_json()
        if not data or not data.get("url"):
            return jsonify({"success": False, "error": "Website URL is required"}), 400

        url = data["url"].strip()

        try:
            from tools.tech_detector.detector import detect_technologies
        except ImportError:
            try:
                from detector import detect_technologies
            except ImportError:
                return jsonify({"success": False, "error": "Detector module not available"}), 500

        result = detect_technologies(url)
        return jsonify(result)

    except RuntimeError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": f"Detection failed: {str(e)}"}), 500
