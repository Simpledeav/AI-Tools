"""
Forex Sentiment Intelligence Analyzer
Rule-based sentiment engine analyzing currency pairs from user-provided context.
No API keys required. Runs entirely locally.
"""

import re
import time
import random


# ─── Currency Pair Database ──────────────────────────────────────────────

CURRENCY_INFO = {
    "EURUSD": {
        "name": "Euro / US Dollar",
        "base": "EUR", "quote": "USD",
        "nickname": "Fiber",
        "avg_daily_volume": "$6.6T",
        "typical_spread": "0.1-0.3 pips",
        "major": True,
        "description": "The most traded currency pair globally. Heavily influenced by ECB and Fed policy divergence."
    },
    "GBPUSD": {
        "name": "British Pound / US Dollar",
        "base": "GBP", "quote": "USD",
        "nickname": "Cable",
        "avg_daily_volume": "$2.2T",
        "typical_spread": "0.3-0.8 pips",
        "major": True,
        "description": "Known for sharp moves on UK economic data and Brexit-related news."
    },
    "USDJPY": {
        "name": "US Dollar / Japanese Yen",
        "base": "USD", "quote": "JPY",
        "nickname": "Gopher",
        "avg_daily_volume": "$2.8T",
        "typical_spread": "0.2-0.5 pips",
        "major": True,
        "description": "Highly sensitive to US-Japan yield differentials and risk sentiment."
    },
    "USDCHF": {
        "name": "US Dollar / Swiss Franc",
        "base": "USD", "quote": "CHF",
        "nickname": "Swissie",
        "avg_daily_volume": "$1.2T",
        "typical_spread": "0.4-0.9 pips",
        "major": True,
        "description": "Swiss Franc is a traditional safe-haven currency. Moves on risk sentiment."
    },
    "AUDUSD": {
        "name": "Australian Dollar / US Dollar",
        "base": "AUD", "quote": "USD",
        "nickname": "Aussie",
        "avg_daily_volume": "$1.4T",
        "typical_spread": "0.5-1.0 pips",
        "major": True,
        "description": "Commodity-linked currency sensitive to China demand and iron ore prices."
    },
    "USDCAD": {
        "name": "US Dollar / Canadian Dollar",
        "base": "USD", "quote": "CAD",
        "nickname": "Loonie",
        "avg_daily_volume": "$1.0T",
        "typical_spread": "0.3-0.7 pips",
        "major": True,
        "description": "Heavily correlated with oil prices due to Canada's petroleum exports."
    },
    "NZDUSD": {
        "name": "New Zealand Dollar / US Dollar",
        "base": "NZD", "quote": "USD",
        "nickname": "Kiwi",
        "avg_daily_volume": "$0.6T",
        "typical_spread": "0.6-1.2 pips",
        "major": True,
        "description": "Agricultural commodity currency, sensitive to dairy prices and RBNZ policy."
    },
    "GBPJPY": {
        "name": "British Pound / Japanese Yen",
        "base": "GBP", "quote": "JPY",
        "nickname": "Geppy",
        "avg_daily_volume": "$0.4T",
        "typical_spread": "1.0-2.5 pips",
        "cross": True,
        "description": "Known for extreme volatility — can move 100+ pips in a single session."
    },
    "EURJPY": {
        "name": "Euro / Japanese Yen",
        "base": "EUR", "quote": "JPY",
        "nickname": "Euppy",
        "avg_daily_volume": "$0.5T",
        "typical_spread": "0.8-2.0 pips",
        "cross": True,
        "description": "Popular cross pair reflecting Eurozone-Japan economic divergence."
    }
}


# ─── Sentiment Analysis Engine ───────────────────────────────────────────

def analyze_pair_sentiment(pair_key: str, market_context: str, economic_events: str,
                           price_levels: str, positioning: str, timeframe: str) -> dict:
    """
    Analyze sentiment for a single currency pair based on provided context.
    Returns dict with sentiment, strength, signal, factors, and narrative.
    """
    ctx = (market_context + " " + economic_events + " " + price_levels + " " + positioning).lower()
    pair_info = CURRENCY_INFO.get(pair_key, {})
    base = pair_info.get("base", pair_key[:3])
    quote = pair_info.get("quote", pair_key[3:])

    # ── Bullish vs Bearish Factor Detection ────────────────────────
    bullish_keywords = []
    bearish_keywords = []

    # Interest rate / central bank keywords
    if any(w in ctx for w in ["rate hike", "tightening", "hawkish", "raise rates", "higher for longer"]):
        if any(w in ctx for w in [base.lower(), "fed", "ecb", "central bank"]):
            bullish_keywords.append("Hawkish central bank stance supporting strength")
        else:
            bearish_keywords.append("Tightening cycle may slow economic growth")

    if any(w in ctx for w in ["rate cut", "easing", "dovish", "lower rates", "stimulus"]):
        if any(w in ctx for w in [quote.lower(), "fed", "central bank"]):
            bullish_keywords.append("Dovish monetary policy expected to weaken currency")
        else:
            bearish_keywords.append("Accommodative policy signals economic weakness")

    # Economic data keywords
    if any(w in ctx for w in ["gdp growth", "strong gdp", "gdp beat"]):
        bullish_keywords.append("Strong economic growth supports positive outlook")
    if any(w in ctx for w in ["gdp miss", "gdp contraction", "recession", "slowdown"]):
        bearish_keywords.append("Economic deceleration raising concerns")

    if any(w in ctx for w in ["cpi beat", "inflation up", "rising inflation", "high cpi"]):
        bullish_keywords.append("Rising inflation may prompt monetary tightening")
    if any(w in ctx for w in ["cpi miss", "inflation down", "cooling inflation", "low cpi"]):
        bearish_keywords.append("Subdued inflation reduces rate hike expectations")

    # Employment
    if any(w in ctx for w in ["jobs beat", "strong payrolls", "low unemployment", "nfp beat"]):
        bullish_keywords.append("Robust labor market supports currency strength")
    if any(w in ctx for w in ["jobs miss", "weak payrolls", "rising unemployment"]):
        bearish_keywords.append("Weak employment data weighs on sentiment")

    # Risk sentiment
    if any(w in ctx for w in ["risk on", "risk appetite", "optimism", "rally"]):
        if base == "USD" or base == "JPY" or base == "CHF":
            bearish_keywords.append("Risk-on environment reduces safe-haven demand")
        else:
            bullish_keywords.append("Positive risk appetite supporting higher-yielding currencies")

    if any(w in ctx for w in ["risk off", "risk aversion", "fear", "uncertainty", "crisis"]):
        if base == "USD" or base == "JPY" or base == "CHF":
            bullish_keywords.append("Safe-haven flows supporting demand")
        else:
            bearish_keywords.append("Risk aversion driving capital to safe havens")

    # Commodity / oil keywords
    if "oil" in ctx and ("up" in ctx or "high" in ctx or "surge" in ctx or "rally" in ctx):
        if "CAD" in pair_key or "NOK" in pair_key or "RUB" in pair_key:
            bullish_keywords.append("Rising oil prices support commodity-linked currency")
    if "oil" in ctx and ("down" in ctx or "low" in ctx or "crash" in ctx or "drop" in ctx):
        if "CAD" in pair_key or "NOK" in pair_key or "RUB" in pair_key:
            bearish_keywords.append("Falling oil prices weigh on commodity-linked currency")

    # Geopolitical
    if any(w in ctx for w in ["geopolitical", "conflict", "war", "sanction", "trade war"]):
        if base == "USD" or base == "JPY" or base == "CHF":
            bullish_keywords.append("Geopolitical tensions drive safe-haven flows")
        else:
            bearish_keywords.append("Geopolitical uncertainty creates downside risk")

    # Trade / tariffs
    if any(w in ctx for w in ["tariff", "trade barrier", "protectionism"]):
        bearish_keywords.append("Trade tensions create economic headwinds")

    # Price action keywords
    if any(w in ctx for w in ["support held", "bounce off support", "double bottom", "bullish engulfing"]):
        bullish_keywords.append("Technical support levels holding — potential upside")
    if any(w in ctx for w in ["resistance held", "rejected at resistance", "double top", "bearish engulfing"]):
        bearish_keywords.append("Technical resistance capping upside — potential decline")

    # Momentum
    if any(w in ctx for w in ["trending higher", "uptrend", "higher high", "bullish momentum"]):
        bullish_keywords.append("Positive momentum and trend structure intact")
    if any(w in ctx for w in ["trending lower", "downtrend", "lower low", "bearish momentum"]):
        bearish_keywords.append("Negative momentum and deteriorating trend structure")

    # Divergence
    if any(w in ctx for w in ["bullish divergence", "positive divergence"]):
        bullish_keywords.append("Bullish divergence suggests potential reversal higher")
    if any(w in ctx for w in ["bearish divergence", "negative divergence"]):
        bearish_keywords.append("Bearish divergence signals potential reversal lower")

    # If no context detected, use neutral factors
    if not bullish_keywords and not bearish_keywords:
        bullish_keywords.append("Pair exhibiting typical range-bound behavior")
        bearish_keywords.append("Lack of clear directional catalyst — monitoring for breakout")

    # Add timeframe-specific notes
    timeframe_notes = {
        "1H": "Intraday volatility driven by short-term order flow and news",
        "4H": "Medium-term momentum aligning with daily technical levels",
        "Daily": "Daily structure reflecting macro sentiment and institutional positioning",
        "Weekly": "Weekly perspective capturing broader trend and swing dynamics"
    }
    if timeframe in timeframe_notes:
        bullish_keywords.append(timeframe_notes[timeframe])

    # ── Scoring ───────────────────────────────────────────────────
    bull_score = len(bullish_keywords) * 12
    bear_score = len(bearish_keywords) * 12

    # Adjust for context richness
    ctx_words = len(ctx.split())
    if ctx_words < 10:
        bull_score -= 10
        bear_score -= 10

    # Normalize to 0-100 net sentiment
    total = bull_score + bear_score
    if total == 0:
        sentiment_strength = 50
        sentiment = "Neutral"
    else:
        net = bull_score - bear_score
        sentiment_strength = max(0, min(100, 50 + net // 2))

        if sentiment_strength >= 65:
            sentiment = "Bullish"
        elif sentiment_strength >= 55:
            sentiment = "Slightly Bullish"
        elif sentiment_strength >= 45:
            sentiment = "Neutral"
        elif sentiment_strength >= 35:
            sentiment = "Slightly Bearish"
        else:
            sentiment = "Bearish"

    # ── Signal Generation ─────────────────────────────────────────
    if sentiment_strength >= 70:
        signal = "BUY"
        confidence = "High"
    elif sentiment_strength >= 60:
        signal = "BUY"
        confidence = "Medium"
    elif sentiment_strength >= 40:
        signal = "WAIT"
        confidence = "Low"
    elif sentiment_strength >= 30:
        signal = "SELL"
        confidence = "Medium"
    else:
        signal = "SELL"
        confidence = "High"

    # ── Key Levels (pattern-based extraction from context) ──────────
    support_levels = []
    resistance_levels = []
    # Try to extract levels from context
    level_pattern = r'(\d+\.?\d{0,4})'
    numbers = re.findall(level_pattern, ctx)
    # Use price proximity logic to suggest levels
    if "support" in ctx:
        for num in numbers[:3]:
            if num and len(num) >= 3:
                support_levels.append(num)
        if not support_levels:
            support_levels = ["Level 1", "Level 2"]
    if "resistance" in ctx:
        for num in numbers[:3]:
            if num and len(num) >= 3 and num not in support_levels:
                resistance_levels.append(num)
        if not resistance_levels:
            resistance_levels = ["Level 1", "Level 2"]

    if not support_levels:
        support_levels = ["Nearby support", "Key support"]
    if not resistance_levels:
        resistance_levels = ["Nearby resistance", "Key resistance"]

    # ── Bias Determination ─────────────────────────────────────────
    if sentiment_strength >= 60:
        short_bias = "Bullish"
        medium_bias = "Bullish" if sentiment_strength >= 70 else "Neutral-Bullish"
    elif sentiment_strength >= 40:
        short_bias = "Neutral"
        medium_bias = "Mixed/Uncertain"
    else:
        short_bias = "Bearish"
        medium_bias = "Bearish" if sentiment_strength <= 30 else "Neutral-Bearish"

    # ── Risk Events ────────────────────────────────────────────────
    risk_events = []
    event_indicators = {
        "nfp": "NFP/Employment Report",
        "cpi": "CPI/Inflation Report",
        "fomc": "FOMC Rate Decision",
        "gdp": "GDP Release",
        "rbnz": "RBNZ Rate Decision",
        "rba": "RBA Rate Decision",
        "boj": "BOJ Rate Decision",
        "boe": "BOE Rate Decision",
        "ecb": "ECB Rate Decision",
        "pm": "PMI Data Release",
        "retail": "Retail Sales Data",
        "jobless": "Jobless Claims"
    }
    for key, label in event_indicators.items():
        if key in ctx:
            risk_events.append(f"Upcoming: {label}")

    if not risk_events and economic_events:
        risk_events.append("Monitor this week's economic calendar for catalysts")

    if not risk_events:
        risk_events.append("Key technical levels in play — monitor for breakout/breakdown")

    # ── Narrative ─────────────────────────────────────────────────
    if sentiment_strength >= 70:
        narrative = f"Strong {sentiment.lower()} momentum on {pair_key} driven by favorable fundamentals and technical alignment."
    elif sentiment_strength >= 55:
        narrative = f"{pair_key} shows {sentiment.lower()} tendencies with mixed signals — watch for confirmation."
    elif sentiment_strength >= 40:
        narrative = f"{pair_key} trading in a balanced range with no clear directional bias on the {timeframe} timeframe."
    else:
        narrative = f"Bearish pressure building on {pair_key} — sellers maintaining control on the {timeframe} timeframe."

    return {
        "pair": pair_key,
        "pair_name": pair_info.get("name", pair_key),
        "sentiment": sentiment,
        "sentiment_strength": sentiment_strength,
        "signal": signal,
        "signal_confidence": confidence,
        "key_levels": {
            "support": support_levels,
            "resistance": resistance_levels
        },
        "bullish_factors": bullish_keywords[:5],
        "bearish_factors": bearish_keywords[:5],
        "risk_events": risk_events,
        "narrative": narrative,
        "short_term_bias": short_bias,
        "medium_term_bias": medium_bias
    }


def analyze_market_overview(pairs_results, market_context: str) -> dict:
    """Generate overall market overview from pair analyses."""
    ctx = market_context.lower()

    # Determine risk sentiment
    risk_on_count = sum(1 for p in pairs_results if p["sentiment_strength"] >= 60)
    risk_off_count = sum(1 for p in pairs_results if p["sentiment_strength"] <= 35)

    if risk_on_count >= len(pairs_results) * 0.6:
        risk_sentiment = "Risk On"
    elif risk_off_count >= len(pairs_results) * 0.5:
        risk_sentiment = "Risk Off"
    else:
        risk_sentiment = "Neutral"

    # USD Strength (derived from USD pairs)
    usd_pairs = [p for p in pairs_results if "USD" in p["pair"]]
    if usd_pairs:
        avg_usd_sentiment = sum(p["sentiment_strength"] for p in usd_pairs) / len(usd_pairs)
        usd_count = sum(1 for p in usd_pairs if "Bullish" in p["sentiment"] or "Bearish" in p["sentiment"])
        # If most USD pairs are bearish on USD side, USD is weak
        usd_bearish = sum(1 for p in usd_pairs if "Bearish" in p["sentiment"] or "Slightly Bearish" in p["sentiment"])
        if usd_bearish > len(usd_pairs) * 0.5 and avg_usd_sentiment < 45:
            usd_strength = "Weak"
        elif usd_bearish < len(usd_pairs) * 0.3 and avg_usd_sentiment > 55:
            usd_strength = "Strong"
        else:
            usd_strength = "Moderate"
    else:
        usd_strength = "Moderate"

    # Key macro themes
    key_themes = []
    if any(w in ctx for w in ["inflation", "cpi", "price"]):
        key_themes.append("Inflation Dynamics")
    if any(w in ctx for w in ["rate", "interest", "central bank", "fed", "ecb"]):
        key_themes.append("Central Bank Policy")
    if any(w in ctx for w in ["geopolitical", "conflict", "war", "sanction"]):
        key_themes.append("Geopolitical Risk")
    if any(w in ctx for w in ["growth", "gdp", "recession", "expansion"]):
        key_themes.append("Economic Growth Outlook")
    if any(w in ctx for w in ["oil", "commodity", "energy"]):
        key_themes.append("Commodity/Energy Prices")
    if any(w in ctx for w in ["trade", "tariff", "china"]):
        key_themes.append("Trade Relations")
    if any(w in ctx for w in ["brexit", "uk"]):
        key_themes.append("UK/EU Dynamics")
    if not key_themes:
        key_themes = ["Market awaiting catalysts", "Technical trading environment"]

    # Top pair
    best_pair = max(pairs_results, key=lambda p: p["sentiment_strength"])
    worst_pair = min(pairs_results, key=lambda p: p["sentiment_strength"])

    market_overview = (
        f"The forex market is currently in a {risk_sentiment.lower()} environment. "
        f"USD is {usd_strength.lower()} against major counterparts. "
        f"Key themes driving price action include {', '.join(key_themes[:3]).lower()}. "
        f"Traders are watching for further catalysts to determine the next directional move."
    )

    return {
        "market_overview": market_overview,
        "risk_sentiment": risk_sentiment,
        "usd_strength": usd_strength,
        "key_themes": key_themes,
        "best_pair": best_pair["pair"],
        "worst_pair": worst_pair["pair"]
    }


def generate_trade_of_week(pairs_results, market_overview) -> dict:
    """Generate a trade idea based on the strongest signal."""
    if not pairs_results:
        return {"pair": "N/A", "direction": "WAIT", "rationale": "No data available", "entry_zone": "—", "target": "—", "stop_area": "—"}

    # Find pair with best signal and high confidence
    best = None
    for p in pairs_results:
        if p["signal"] in ("BUY", "SELL") and p["signal_confidence"] in ("High", "Medium"):
            if best is None or p["sentiment_strength"] > best["sentiment_strength"]:
                best = p

    if best is None:
        best = pairs_results[0]

    direction = best["signal"]
    pair = best["pair"]
    rationale = (
        f"{pair} shows {best['sentiment'].lower()} momentum with {best['sentiment_strength']}/100 strength. "
        f"{'Bullish factors dominate' if direction == 'BUY' else 'Bearish pressure is prevailing'} "
        f"in the current market environment."
    )

    return {
        "pair": pair,
        "direction": direction,
        "rationale": rationale,
        "entry_zone": "On confirmation (pullback to support/resistance)",
        "target": "Previous swing high/low",
        "stop_area": "Below/above recent swing low/high",
        "risk_reward": "1:2 or better"
    }


# ─── Main Analysis Function ──────────────────────────────────────────────

def analyze_sentiment(data: dict) -> dict:
    """
    Main analysis function. Takes forex sentiment input data, returns full report.
    """
    start_time = time.time()

    pairs = data.get("pairs", ["EURUSD", "GBPUSD"])
    if isinstance(pairs, str):
        pairs = [p.strip() for p in pairs.split(",") if p.strip()]

    # Limit to 5 pairs
    pairs = pairs[:5]

    timeframe = data.get("timeframe", "Daily")
    market_context = data.get("market_context", "")
    economic_events = data.get("economic_events", "")
    price_levels = data.get("current_price_levels", "")
    positioning = data.get("trader_positioning", "")
    analysis_mode = data.get("analysis_mode", "Full Analysis")

    # Analyze each pair
    pairs_results = []
    for pair_key in pairs:
        if pair_key in CURRENCY_INFO:
            result = analyze_pair_sentiment(
                pair_key, market_context, economic_events,
                price_levels, positioning, timeframe
            )
            pairs_results.append(result)

    if not pairs_results:
        return {"success": False, "error": "No valid currency pairs provided. Valid pairs: " + ", ".join(CURRENCY_INFO.keys())}

    # Market overview
    market_overview_data = analyze_market_overview(pairs_results, market_context)

    # Trade of the week (only for Full Analysis or Trade Signal modes)
    if analysis_mode in ("Full Analysis", "Trade Signal"):
        trade_week = generate_trade_of_week(pairs_results, market_overview_data)
    else:
        trade_week = None

    # Risk warning
    risk_warning = (
        "This analysis is for informational purposes only and does not constitute financial advice. "
        "Forex trading carries significant risk. Always use proper risk management and consult a financial advisor."
    )

    return {
        "success": True,
        "analysis_timestamp": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
        "pairs": pairs_results,
        "market_overview": market_overview_data["market_overview"],
        "risk_sentiment": market_overview_data["risk_sentiment"],
        "usd_strength": market_overview_data["usd_strength"],
        "key_themes": market_overview_data["key_themes"],
        "trade_of_the_week": trade_week,
        "analysis_mode": analysis_mode,
        "timeframe": timeframe,
        "risk_warning": risk_warning,
        "analysis_time": f"{time.time() - start_time:.1f}s"
    }
