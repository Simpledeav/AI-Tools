from flask import Blueprint, render_template, request, jsonify
import traceback
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

contract_risk_bp = Blueprint("contract_risk", __name__, template_folder="../../templates",
                             static_folder="../../static")


@contract_risk_bp.route("/")
def index():
    return render_template("contract_risk/index.html", current_page="contract_risk")


@contract_risk_bp.route("/analyze", methods=["POST"])
def analyze():
    try:
        data = request.get_json()
        if not data or not data.get("contract_text"):
            return jsonify({"success": False, "error": "Contract text is required"}), 400

        text = data["contract_text"].strip()
        if len(text) < 50:
            return jsonify({"success": False, "error": "Contract text is too short (min 50 characters)"}), 400

        try:
            from tools.contract_risk.analyzer import analyze_contract
        except ImportError:
            try:
                from analyzer import analyze_contract
            except ImportError:
                return jsonify({"success": False, "error": "Analyzer module not available"}), 500

        result = analyze_contract(data)
        return jsonify(result)

    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": f"Analysis failed: {str(e)}"}), 500
