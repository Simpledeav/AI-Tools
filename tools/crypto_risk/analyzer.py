"""
Crypto Risk Analyzer
Rule-based risk scoring engine across 9 dimensions.
No API keys required. Runs entirely locally.
"""

import re
import time
import math


# ─── Risk Scoring Functions ─────────────────────────────────────────────

def score_market_risk(data):
    """Market risk based on volatility, market cap, age."""
    score = 50
    asset_type = (data.get("asset_type", "") or "").lower()

    # Asset type risk
    type_risk = {
        "meme": 30, "nft": 25, "defi": 15, "stablecoin": -10,
        "l1 blockchain": 0, "layer 1": 0, "l2": 5, "layer 2": 5,
        "exchange token": 10, "privacy coin": 20
    }
    for t, risk in type_risk.items():
        if t in asset_type:
            score += risk

    age = (data.get("age_years", "0") or "0")
    try:
        age_val = float(age)
        if age_val >= 5:
            score -= 15
        elif age_val >= 3:
            score -= 10
        elif age_val >= 1:
            score -= 5
        else:
            score += 10  # New projects are high risk
    except (ValueError, TypeError):
        score += 5

    mcap = (data.get("market_cap", "") or "").lower()
    mcap_match = re.search(r'(\d+\.?\d*)\s*(b|m|t|billion|million|trillion)?', mcap.replace("$", ""))
    if mcap_match:
        val = float(mcap_match.group(1))
        unit = (mcap_match.group(2) or "").lower()
        if unit in ("b", "billion"):
            val *= 1000 if unit == "b" else 1
        if val >= 10000:  # >10B
            score -= 10
        elif val >= 1000:  # >1B
            score -= 5
        elif val >= 10:  # >10M
            score += 5
        else:
            score += 10  # Low cap = higher risk
    else:
        score += 5  # Unknown mcap

    price = (data.get("current_price", "") or "").lower()
    if price and price != "0":
        score += 3  # Stable-ish price signal

    return min(100, max(0, score))


def score_liquidity_risk(data):
    """Liquidity risk based on exchange listings, volume."""
    score = 50

    listings = (data.get("exchange_listings", "") or "").lower()
    major_exchanges = ["binance", "coinbase", "kraken", "bybit", "okx", "bitfinex"]
    listed_count = sum(1 for e in major_exchanges if e in listings)
    score -= listed_count * 8  # More listings = less risk

    if "decentralized" in listings or "dex" in listings or "uniswap" in listings:
        score += 10

    liquidity = (data.get("liquidity_info", "") or "").lower()
    if "high" in liquidity:
        score -= 10
    elif "low" in liquidity:
        score += 15
    elif "medium" in liquidity:
        score += 5

    return min(100, max(0, score))


def score_regulatory_risk(data):
    """Regulatory risk based on asset type, team info."""
    score = 50

    asset_type = (data.get("asset_type", "") or "").lower()
    if "privacy" in asset_type or "monero" in asset_type:
        score += 25
    elif "meme" in asset_type:
        score += 10
    elif "stablecoin" in asset_type:
        score += 15
    elif "defi" in asset_type:
        score += 10
    elif "exchange" in asset_type:
        score += 5

    team = (data.get("team_info", "") or "").lower()
    if "anonymous" in team:
        score += 15
    elif "known" in team or "doxxed" in team:
        score -= 10
    elif "vc" in team or "venture" in team or "backed" in team:
        score -= 5

    return min(100, max(0, score))


def score_technology_risk(data):
    """Technology risk based on audit status, project age, use case."""
    score = 50

    audit = (data.get("audit_status", "") or "").lower()
    if "audited" in audit and "not" not in audit and "partially" not in audit:
        score -= 15
    elif "partial" in audit or "partially" in audit:
        score -= 5
    elif "not" in audit or "no audit" in audit or "unaudited" in audit:
        score += 20
    else:
        score += 10  # Unknown audit status

    use_case = (data.get("use_case", "") or "").lower()
    if use_case and len(use_case) > 50:
        score -= 5  # Well-defined use case

    description = (data.get("project_description", "") or "").lower()
    if "github" in description or "open source" in description:
        score -= 5
    if "audit" in description:
        score -= 3

    return min(100, max(0, score))


def score_team_risk(data):
    """Team risk based on team info, project description."""
    score = 50

    team = (data.get("team_info", "") or "").lower()
    if "anonymous" in team:
        score += 20
    elif "doxxed" in team or "known" in team:
        score -= 10
    elif "vc" in team or "backed" in team or "venture" in team:
        score -= 10

    desc = (data.get("project_description", "") or "").lower()
    if "founder" in desc or "ceo" in desc or "cto" in desc:
        score -= 5
    if "linkedin" in desc:
        score -= 3

    return min(100, max(0, score))


def score_tokenomics_risk(data):
    """Tokenomics risk based on supply, distribution."""
    score = 50

    circ = (data.get("circulating_supply", "") or "").lower()
    total = (data.get("total_supply", "") or "").lower()

    circ_match = re.search(r'(\d+\.?\d*)\s*(b|m|t|billion|million|trillion)?', circ)
    total_match = re.search(r'(\d+\.?\d*)\s*(b|m|t|billion|million|trillion)?', total)

    circ_val = 0
    total_val = 0

    if circ_match:
        val = float(circ_match.group(1))
        u = (circ_match.group(2) or "").lower()
        if u in ("b", "billion"): val *= 1e9
        elif u in ("m", "million"): val *= 1e6
        elif u in ("t", "trillion"): val *= 1e12
        circ_val = val

    if total_match:
        val = float(total_match.group(1))
        u = (total_match.group(2) or "").lower()
        if u in ("b", "billion"): val *= 1e9
        elif u in ("m", "million"): val *= 1e6
        elif u in ("t", "trillion"): val *= 1e12
        total_val = val

    if total_val > 0 and circ_val > 0:
        circ_pct = (circ_val / total_val) * 100
        if circ_pct < 20:
            score += 15  # Low circulating supply = high inflation risk
        elif circ_pct < 50:
            score += 5
        elif circ_pct > 90:
            score -= 5  # Mostly circulated

    tokenomics = (data.get("tokenomics_info", "") or "").lower()
    if "vest" in tokenomics:
        score -= 5
    if "lock" in tokenomics:
        score -= 3
    if "unlock" in tokenomics:
        score += 10  # Upcoming unlocks = sell pressure
    if "inflation" in tokenomics:
        score += 8
    if "burn" in tokenomics:
        score -= 5

    return min(100, max(0, score))


def score_smart_contract_risk(data):
    """Smart contract risk based on audit, asset type."""
    score = 50

    audit = (data.get("audit_status", "") or "").lower()
    if "audited" in audit and "not" not in audit:
        score -= 15
    elif "not" in audit or "no audit" in audit:
        score += 25
    else:
        score += 10

    asset_type = (data.get("asset_type", "") or "").lower()
    if "l1" in asset_type or "layer 1" in asset_type or "bitcoin" in asset_type:
        score -= 15  # Established L1s have proven security
    elif "meme" in asset_type:
        score += 5
    elif "defi" in asset_type:
        score += 10  # DeFi = higher contract risk

    age = (data.get("age_years", "0") or "0")
    try:
        if float(age) >= 3:
            score -= 10
    except (ValueError, TypeError):
        pass

    return min(100, max(0, score))


def score_competition_risk(data):
    """Competition risk based on asset type, project description."""
    score = 50

    asset_type = (data.get("asset_type", "") or "").lower()
    type_comp = {
        "l1 blockchain": 10, "layer 1": 10, "defi": 15,
        "exchange token": 10, "stablecoin": 15, "nft": 10,
        "meme": 5, "privacy coin": -5, "l2": 10, "layer 2": 10
    }
    for t, risk in type_comp.items():
        if t in asset_type:
            score += risk

    desc = (data.get("project_description", "") or "").lower()
    if "unique" in desc or "first" in desc or "only" in desc:
        score -= 5
    if "competition" in desc or "competitor" in desc:
        score -= 3  # Aware of competition = better

    return min(100, max(0, score))


def score_sentiment_risk(data):
    """Sentiment risk based on recent news, price action."""
    score = 50

    news = (data.get("recent_news", "") or "").lower()
    positive_kw = ["partnership", "upgrade", "listing", "adoption", "all-time high",
                    "ath", "institutional", "etf", "bullish", "rally"]
    negative_kw = ["hack", "exploit", "rug", "crash", "dump", "fud", "scam",
                   "regulatory", "ban", "delist", "investigation", "lawsuit"]

    for kw in positive_kw:
        if kw in news:
            score -= 5
    for kw in negative_kw:
        if kw in news:
            score += 12

    horizon = (data.get("investment_horizon", "") or "").lower()
    if "short" in horizon:
        score += 10
    elif "long" in horizon:
        score -= 5

    return min(100, max(0, score))


# ─── Main Analysis ──────────────────────────────────────────────────────

def analyze_crypto(data: dict) -> dict:
    """Main analysis function. Takes crypto data, returns full risk report."""
    start_time = time.time()
    asset_name = data.get("asset_name", "Unknown")
    ticker = data.get("ticker", "")

    # Calculate all risk scores (0-100, HIGHER = MORE RISK)
    risk_scores = {
        "market_risk": score_market_risk(data),
        "liquidity_risk": score_liquidity_risk(data),
        "regulatory_risk": score_regulatory_risk(data),
        "technology_risk": score_technology_risk(data),
        "team_risk": score_team_risk(data),
        "tokenomics_risk": score_tokenomics_risk(data),
        "smart_contract_risk": score_smart_contract_risk(data),
        "competition_risk": score_competition_risk(data),
        "sentiment_risk": score_sentiment_risk(data)
    }

    # Overall risk score (average)
    overall = int(sum(risk_scores.values()) / len(risk_scores))

    # Risk category
    if overall <= 30:
        category = "Low"
    elif overall <= 50:
        category = "Moderate"
    elif overall <= 70:
        category = "High"
    else:
        category = "Extreme"

    # Investment suitability
    if overall <= 30:
        suitability = "Suitable for most investors as a core portfolio holding"
    elif overall <= 50:
        suitability = "Suitable as a satellite holding with proper position sizing"
    elif overall <= 70:
        suitability = "Only suitable for experienced investors with high risk tolerance"
    else:
        suitability = "Not recommended — speculative asset with extreme risk profile"

    # Risk explanations
    explanations = {}
    for key in risk_scores:
        val = risk_scores[key]
        if val >= 65:
            explanations[key] = f"High risk ({val}/100) — requires careful monitoring"
        elif val >= 40:
            explanations[key] = f"Moderate risk ({val}/100) — acceptable with proper management"
        else:
            explanations[key] = f"Low risk ({val}/100) — manageable"
    explanations["market_risk"] = f"Market position: {risk_scores['market_risk']}/100"

    # Flags
    red_flags = []
    green_flags = []

    if risk_scores["team_risk"] >= 60:
        red_flags.append("Anonymous or unverifiable team")
    if risk_scores["smart_contract_risk"] >= 65:
        red_flags.append("No or limited smart contract audit")
    if risk_scores["regulatory_risk"] >= 60:
        red_flags.append("High regulatory uncertainty")
    if risk_scores["tokenomics_risk"] >= 60:
        red_flags.append("Concerning tokenomics — potential inflation or unlock pressure")
    if risk_scores["liquidity_risk"] >= 60:
        red_flags.append("Limited exchange listings or low liquidity")
    if risk_scores["sentiment_risk"] >= 65:
        red_flags.append("Negative sentiment — recent adverse events detected")
    if risk_scores["technology_risk"] >= 60:
        red_flags.append("Technology concerns — unproven or unaudited codebase")

    if risk_scores["team_risk"] <= 30:
        green_flags.append("Known/verifiable team with relevant experience")
    if risk_scores["technology_risk"] <= 30:
        green_flags.append("Audited and battle-tested technology")
    if risk_scores["market_risk"] <= 30:
        green_flags.append("Established market presence with strong fundamentals")
    if risk_scores["liquidity_risk"] <= 30:
        green_flags.append("Strong liquidity with multiple tier-1 exchange listings")
    if risk_scores["tokenomics_risk"] <= 30:
        green_flags.append("Sound tokenomics with sustainable supply schedule")

    # Risk factors (top risks)
    sorted_risks = sorted(risk_scores.items(), key=lambda x: x[1], reverse=True)
    risk_factors = []
    for k, v in sorted_risks[:4]:
        label = k.replace("_", " ").title()
        risk_factors.append(f"{label} ({v}/100)")

    # Protective factors
    sorted_protected = sorted(risk_scores.items(), key=lambda x: x[1])
    protective_factors = []
    for k, v in sorted_protected[:3]:
        if v <= 40:
            label = k.replace("_", " ").title()
            protective_factors.append(f"Strong {label.lower()} ({v}/100)")

    # Assessments
    tokenomics = (data.get("tokenomics_info", "") or "")
    if tokenomics and len(tokenomics) > 20:
        tokenomics_assessment = f"Tokenomics indicate {'sound' if risk_scores['tokenomics_risk'] <= 40 else 'concerning'} supply dynamics. {'Vesting schedules and token locks provide stability.' if 'vest' in tokenomics.lower() else 'Further analysis of distribution and unlock schedules recommended.'}"
    else:
        tokenomics_assessment = "Limited tokenomics data provided. Detailed supply schedule and distribution analysis recommended."

    tech = (data.get("audit_status", "") or "")
    if "audited" in tech.lower():
        technology_assessment = "The project has undergone security audits, which is a positive signal. Review audit reports for specific findings."
    else:
        technology_assessment = "No security audit confirmed. This significantly increases smart contract and technology risk."

    market_pos = f"{asset_name} operates in the {data.get('asset_type', 'cryptocurrency')} space. "
    mcap = (data.get("market_cap", "") or "")
    if mcap:
        market_pos += f"With a market cap of {mcap}, it holds a {'significant' if risk_scores['market_risk'] <= 35 else 'modest'} position in the market."
    else:
        market_pos += "Market cap data not provided for position assessment."

    # Scenarios
    scenarios = {
        "bull_case": f"Favorable market conditions and project milestones drive adoption. {asset_name} captures meaningful market share in its category.",
        "base_case": f"{asset_name} follows broader market trends with moderate growth. Risk/reward is {'balanced' if overall <= 50 else 'skewed to downside'} at current levels.",
        "bear_case": f"Regulatory headwinds, competition, or market downturn significantly impact {asset_name}'s value proposition and price."
    }

    # Portfolio allocation
    if overall <= 30:
        allocation = "5-10% of portfolio (core holding)"
    elif overall <= 50:
        allocation = "2-5% of portfolio (satellite position)"
    elif overall <= 70:
        allocation = "1-2% of portfolio (speculative)"
    else:
        allocation = "0-1% of portfolio (if at all)"

    # Mitigation strategies
    strategies = []
    if risk_scores["regulatory_risk"] >= 50:
        strategies.append("Monitor regulatory developments in key jurisdictions")
    if risk_scores["smart_contract_risk"] >= 50:
        strategies.append("Use hardware wallets and consider insurance protocols")
    if risk_scores["liquidity_risk"] >= 50:
        strategies.append("Use limit orders and avoid trading during low liquidity periods")
    if risk_scores["tokenomics_risk"] >= 50:
        strategies.append("Track unlock schedules and inflation rates")
    if risk_scores["sentiment_risk"] >= 50:
        strategies.append("Set stop-losses and monitor social sentiment closely")
    if not strategies:
        strategies.append("Standard position sizing and portfolio diversification")
        strategies.append("Regular rebalancing and profit-taking at target levels")

    # Verdict
    if overall <= 30:
        verdict = f"{asset_name} presents a balanced risk profile suitable for most portfolios. Continue monitoring key metrics."
    elif overall <= 50:
        verdict = f"{asset_name} carries moderate risk. Position sizing and risk management are essential."
    elif overall <= 70:
        verdict = f"{asset_name} is a high-risk asset. Only consider if you have strong conviction and high risk tolerance."
    else:
        verdict = f"{asset_name} carries extreme risk. Proceed with maximum caution and consider alternative investments."

    # Similar assets
    asset_type = (data.get("asset_type", "") or "").lower()
    similar_map = {
        "l1": ["Ethereum", "Solana", "Avalanche"],
        "layer 1": ["Ethereum", "Solana", "Avalanche"],
        "defi": ["Uniswap", "Aave", "Curve"],
        "meme": ["Dogecoin", "Shiba Inu", "Pepe"],
        "nft": ["Flow", "Immutable X", "Enjin"],
        "stablecoin": ["USDC", "DAI", "Frax"],
        "exchange": ["BNB", "CRO", "LEO"],
        "privacy": ["Monero", "Zcash", "Dash"],
        "l2": ["Arbitrum", "Optimism", "Polygon"],
        "layer 2": ["Arbitrum", "Optimism", "Polygon"],
    }
    similar_assets = ["Industry benchmarks"]
    for t, assets in similar_map.items():
        if t in asset_type:
            similar_assets = assets
            break

    return {
        "success": True,
        "asset": f"{asset_name} ({ticker})" if ticker else asset_name,
        "overall_risk_score": overall,
        "risk_category": category,
        "investment_suitability": suitability,
        "risk_scores": risk_scores,
        "risk_explanations": explanations,
        "red_flags": red_flags,
        "green_flags": green_flags,
        "risk_factors": risk_factors,
        "protective_factors": protective_factors,
        "tokenomics_assessment": tokenomics_assessment,
        "technology_assessment": technology_assessment,
        "market_position_assessment": market_pos,
        "scenarios": scenarios,
        "recommended_portfolio_allocation": allocation,
        "risk_mitigation_strategies": strategies,
        "similar_assets": similar_assets,
        "verdict": verdict,
        "disclaimer": "This analysis is for informational purposes only and does not constitute financial advice. Cryptocurrency investments carry significant risk.",
        "analysis_time": f"{time.time() - start_time:.1f}s"
    }
