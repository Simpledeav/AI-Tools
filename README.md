# AI Tools Suite

**10 production-ready AI-powered web tools — zero API keys required. 100% free and self-hosted.**

A comprehensive business intelligence platform with tools for due diligence, market analysis, SEO, recruitment, contract review, and cryptocurrency market monitoring with live data and browser alerts.

---

## 🚀 Features

### 10 Core Tools

| # | Tool | Description | Endpoint |
|---|------|-------------|----------|
| 1 | **Due Diligence** | 6-dimension startup scoring (team, market, product, traction, financials, competition) with SWOT, red flags, valuation estimates, and investor recommendations | `/due-diligence/` |
| 2 | **Forex Sentiment** | Real-time sentiment analysis across 9 major currency pairs with bullish/bearish factor detection, market pulse, and trade-of-the-week signals | `/forex-sentiment/` |
| 3 | **Crypto Risk** | 9-dimension cryptocurrency risk scoring (market, liquidity, regulatory, technology, team, tokenomics, smart contract, competition, sentiment) with **live Orion Terminal market data** | `/crypto-risk/` |
| 4 | **Tech Detector** | Website technology stack analysis — detects CMS, JS frameworks, CSS frameworks, analytics, hosting, CDN, and more via HTML/header fingerprinting | `/tech-detector/` |
| 5 | **Competitor Monitor** | Competitive landscape analysis with 3-step wizard, competitor profiling, feature matrix, SWOT, market gaps, and strategic recommendations | `/competitor-monitor/` |
| 6 | **SEO Audit** | On-page SEO analysis across 8 dimensions (meta tags, headings, images, links, performance, content, mobile, security) with score grading | `/seo-audit/` |
| 7 | **Pitch Analyzer** | 6-dimension pitch deck evaluation (problem, solution, market, business model, traction, team) with investor questions and recommendations | `/pitch-analyzer/` |
| 8 | **Resume ATS** | Resume ATS compatibility scanner with keyword matching, section analysis, formatting checks, and optimization tips | `/resume-ats/` |
| 9 | **Contract Risk** | Legal contract clause analyzer detecting 12+ clause types and 15+ risk patterns with severity ratings and recommendations | `/contract-risk/` |
| 10 | **Company Intel** | Company intelligence report generator with SWOT, market position, financial health analysis, growth signals, and risk factors | `/company-intel/` |

### 🔴 Live Crypto Market Data (Crypto Risk Tool)

The Crypto Risk tool integrates with **Orion Terminal** to provide real-time market data:

- **604+ cryptocurrency tickers** streamed via server-side proxy (API URL never exposed to frontend)
- **Full sortable market table** with columns: Asset, Price, 1h%, 24h%, Funding Rate, OI (USD), Volume 24h, Volatility
- **5-second auto-refresh** with cached server-side fetching
- **Browser Notification alerts** — set price thresholds (above/below) per asset
  - Click the bell 🔕 icon next to any asset
  - Choose condition (above/below) and target price
  - Get browser notifications when the price hits your target
  - Alerts persist in localStorage across sessions
  - Red "Remove Alert" button for active alerts

### 🎨 Design

- **Dark/Light mode** — toggle via theme button, persisted to localStorage
- **Zero theme flash** — inline blocking script reads localStorage before first paint
- **Responsive** — sidebar collapses on mobile with hamburger menu
- **CSS variable theming** — `var(--bg-primary)`, `var(--text-primary)`, etc.
- **Primary color**: Light green (`#4ade80`)
- **Dark mode**: Black (`#000000`) backgrounds with dark cards

---

## 🏗 Architecture

```
ai-tools-suite/
├── app.py                 # Flask application factory + blueprint registration
├── config.py              # Configuration (models, uploads, themes)
├── requirements.txt       # Python dependencies
├── .gitignore
├── README.md
│
├── tools/                 # Individual tool modules (blueprints)
│   ├── due_diligence/     # Tool 1: Startup Due Diligence
│   │   ├── __init__.py
│   │   ├── routes.py      # Flask routes (GET page, POST analyze)
│   │   └── analyzer.py    # Rule-based scoring engine + FLAN-T5 AI
│   ├── forex_sentiment/   # Tool 2: Forex Sentiment
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   └── analyzer.py
│   ├── crypto_risk/       # Tool 3: Crypto Risk (+ Orion integration)
│   │   ├── __init__.py
│   │   ├── routes.py      # analyze, live-data, alerts, thresholds endpoints
│   │   ├── analyzer.py    # 9-dimension risk scoring engine
│   │   ├── orion_service.py  # Server-side Orion Terminal API proxy
│   │   └── alert_engine.py   # Market event detection + alert generation
│   ├── tech_detector/     # Tool 4: Website Tech Detector
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   └── detector.py    # urllib fetch + fingerprint matching
│   ├── competitor_monitor/ # Tool 5: Competitor Monitor
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   └── analyzer.py
│   ├── seo_audit/         # Tool 6: SEO Audit
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   └── analyzer.py    # 8-dimension on-page SEO scoring
│   ├── pitch_analyzer/    # Tool 7: Pitch Deck Analyzer
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   └── analyzer.py    # 6-dimension pitch scoring
│   ├── resume_ats/        # Tool 8: Resume ATS Scanner
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   └── analyzer.py    # Keyword matching + formatting analysis
│   ├── contract_risk/     # Tool 9: Contract Risk Analyzer
│   │   ├── __init__.py
│   │   ├── routes.py
│   │   └── analyzer.py    # 12-clause + 15-risk pattern detection
│   └── company_intel/     # Tool 10: Company Intelligence
│       ├── __init__.py
│       ├── routes.py
│       └── analyzer.py    # SWOT + market + financial analysis
│
├── templates/             # Jinja2 templates
│   ├── base.html          # Master layout (sidebar, topbar, theme)
│   ├── index.html         # Home page with 10 tool cards
│   ├── 404.html, 500.html # Error pages
│   └── {tool}/index.html  # Per-tool templates
│
├── static/
│   ├── js/
│   │   ├── main.js        # Shared utilities (theme, loading, toasts, AJAX)
│   │   └── sidebar.js     # Collapse/expand, mobile hamburger
│   └── css/
│       └── custom.css     # Scrollbar, animations, skeleton loaders
│
└── uploads/               # File upload directory (gitignored)
```

### Architecture Principles

- **Blueprint-per-tool**: Each tool is a self-contained Flask blueprint with its own routes, analyzer, and template
- **Lazy imports**: Analyzers imported inside route handlers — tools don't import each other's dependencies
- **Graceful degradation**: AI model imports wrapped in try/except — tools work without optional ML packages
- **Server-side secrets**: Orion Terminal API URL kept server-side in `orion_service.py`, never sent to the browser
- **Shared frontend utilities**: `main.js` provides theme toggle, toast notifications, loading states, AJAX helpers, and form utilities used by all tools

---

## 📦 Installation

### Prerequisites

- Python 3.10+
- pip (Python package manager)
- Git (optional)

### Setup

```bash
# 1. Clone or navigate to the project
cd ai-tools-suite

# 2. Create virtual environment
python3 -m venv venv

# 3. Activate it
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate          # Windows

# 4. Install dependencies
pip install -r requirements.txt

# 5. (Optional) Install PyTorch for AI-enhanced Due Diligence
# Note: PyTorch may not have wheels for Python 3.14+
# Use Python 3.11 or 3.12 for full compatibility:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# 6. Run the app
python app.py

# 7. Open in browser
open http://localhost:5050
```

### Troubleshooting PyTorch

If `pip install torch` fails with "No matching distribution found", your Python version may be too new. PyTorch requires Python 3.11 or 3.12.

```bash
# Check Python version
python3 --version

# If 3.13+, create a compatible venv:
python3.11 -m venv venv311
source venv311/bin/activate
pip install -r requirements.txt
```

All 10 tools work **without PyTorch** — the AI enhancement is optional and falls back to rule-based content gracefully.

---

## 🎮 Usage

### Starting the App

```bash
cd ai-tools-suite
source venv/bin/activate
python app.py
```

The app runs on **http://localhost:5050** by default. If port 5050 is taken, change it in `app.py`:

```python
app.run(host="0.0.0.0", port=8080)
```

### Using a Tool

1. Open the app in your browser
2. Click any tool card on the home page (or use the sidebar)
3. Fill in the form with your data
4. Click the action button (varies by tool: "Analyze", "Audit", "Scan", "Generate")
5. View results — most tools show scores, visual charts, and actionable recommendations

### Keyboard Shortcuts

- **Escape**: Close alert modals (Crypto Risk tool)

---

## 📡 API Endpoints

### All Tools (POST)

Each tool exposes a POST endpoint that accepts JSON and returns JSON:

| Tool | Endpoint | Required Fields |
|------|----------|----------------|
| Due Diligence | `POST /due-diligence/analyze` | `company_name` |
| Forex Sentiment | `POST /forex-sentiment/analyze` | `pairs` (array) |
| Crypto Risk | `POST /crypto-risk/analyze` | `asset_name` |
| Tech Detector | `POST /tech-detector/detect` | `url` |
| Competitor Monitor | `POST /competitor-monitor/analyze` | `my_company.name`, `competitors` |
| SEO Audit | `POST /seo-audit/audit` | `url` |
| Pitch Analyzer | `POST /pitch-analyzer/analyze` | `company_name` or `problem` |
| Resume ATS | `POST /resume-ats/analyze` | `resume_text` |
| Contract Risk | `POST /contract-risk/analyze` | `contract_text` |
| Company Intel | `POST /company-intel/generate` | `company_name` |

### Crypto Risk — Live Data Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/crypto-risk/live-data` | GET | Full Orion market snapshot with alerts |
| `/crypto-risk/alerts` | GET | Active alerts (`?asset=ETH&since=1234567890`) |
| `/crypto-risk/alerts/clear` | POST | Clear alerts (`{"asset": "ETH"}`) |
| `/crypto-risk/thresholds` | POST | Set alert thresholds (`{"price_change_1h": 5.0}`) |

### Health

```
GET /health → {"status": "ok", "app": "AI Tools Suite"}
```

---

## 🔧 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3, Flask 3.0 |
| **Frontend** | jQuery, Tailwind CSS (via CDN), CSS custom properties |
| **Templating** | Jinja2 |
| **AI/ML** | Hugging Face Transformers, FLAN-T5-small (optional) |
| **Live Data** | Orion Terminal API (server-side proxy) |
| **Dependencies** | See `requirements.txt` |

---

## 🗺 Future Enhancements

### Short-term

- [ ] **Threshold Configuration UI** — Add sliders to adjust alert sensitivity (price change %, funding rate, volume surge) directly in the Crypto Risk tool
- [ ] **Alert Dashboard** — A dedicated view showing all active user alerts with current status vs target
- [ ] **Export Reports** — PDF/CSV export for all 10 tools' results
- [ ] **Historical Data** — Store and chart historical market data from Orion Terminal

### Medium-term

- [ ] **Database persistence** — Replace localStorage with SQLite/PostgreSQL for user alerts
- [ ] **WebSocket support** — Replace 5-second polling with WebSocket connection for true real-time updates
- [ ] **Multi-user support** — User accounts with saved analyses and preferences
- [ ] **API key management** — Allow users to add their own API keys for external data providers
- [ ] **Dark mode improvements** — Additional color scheme options (e.g., sepia, blue light)
- [ ] **i18n** — Internationalization support for multi-language UI

### Long-term

- [ ] **AI model fine-tuning** — Fine-tune FLAN-T5 on domain-specific data for better analysis narratives
- [ ] **Portfolio tracker** — Track crypto positions with P&L, alerts, and risk metrics
- [ ] **Backtesting** — Historical backtesting of trading signals and risk models
- [ ] **Browser extension** — Right-click any website to run Tech Detector or SEO Audit
- [ ] **Mobile app** — React Native or Flutter frontend for on-the-go alerts

---

## 📄 License

This project is for educational and personal use. All tools use publicly available data and open-source models. No API keys or paid services are required.

---

## 🙏 Credits

- **Orion Terminal** — Real-time cryptocurrency market data via their public screener API
- **Hugging Face** — Open-source transformer models (FLAN-T5-small, sentence-transformers)
- **Flask** — Python web framework
- **Tailwind CSS** — Utility-first CSS framework

---

*Built with [Codebuff](https://codebuff.com) — AI-powered CLI tooling.*
