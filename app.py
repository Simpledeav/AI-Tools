"""
AI Tools Suite — Main Application
10 production-ready AI-powered web tools using local Hugging Face models.
Zero API keys required. 100% free and self-hosted.
"""

import os
from flask import Flask, render_template, jsonify

def create_app():
    app = Flask(__name__)
    app.config.from_pyfile("config.py")

    # ── Ensure upload directory exists ────────────────────────────────
    os.makedirs(app.config.get("UPLOAD_FOLDER", "uploads"), exist_ok=True)

    # ── Import and register blueprints ────────────────────────────────
    # Each tool is registered as its own blueprint module.
    # Tools not yet built will be silently skipped.

    blueprints = [
        ("tools.due_diligence.routes",      "due_diligence_bp",      "/due-diligence"),
        ("tools.forex_sentiment.routes",     "forex_sentiment_bp",    "/forex-sentiment"),
        ("tools.crypto_risk.routes",         "crypto_risk_bp",        "/crypto-risk"),
        ("tools.tech_detector.routes",       "tech_detector_bp",      "/tech-detector"),
        ("tools.competitor_monitor.routes",  "competitor_monitor_bp", "/competitor-monitor"),
        ("tools.seo_audit.routes",           "seo_audit_bp",          "/seo-audit"),
        ("tools.pitch_analyzer.routes",      "pitch_analyzer_bp",     "/pitch-analyzer"),
        ("tools.resume_ats.routes",          "resume_ats_bp",         "/resume-ats"),
        ("tools.contract_risk.routes",       "contract_risk_bp",      "/contract-risk"),
        ("tools.company_intel.routes",       "company_intel_bp",      "/company-intel"),
    ]

    for module_path, bp_name, url_prefix in blueprints:
        try:
            module = __import__(module_path, fromlist=[bp_name])
            blueprint = getattr(module, bp_name)
            app.register_blueprint(blueprint, url_prefix=url_prefix)
            print(f"  ✓ Registered: {url_prefix}")
        except (ImportError, AttributeError) as e:
            print(f"  - Skipped {url_prefix}: {e}")

    # ── Root Route ─────────────────────────────────────────────────────
    @app.route("/")
    def index():
        return render_template("index.html")

    # ── Health Check ────────────────────────────────────────────────────
    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "app": "AI Tools Suite"})

    # ── Error Handlers ─────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("500.html"), 500

    return app


if __name__ == "__main__":
    app = create_app()
    print("\n" + "=" * 50)
    print("  AI Tools Suite — Starting up...")
    print("  Open: http://localhost:5050")
    print("=" * 50 + "\n")
    app.run(
        host="0.0.0.0",
        port=5050,
        debug=app.config.get("DEBUG", True),
        threaded=True
    )
