"""
AI Startup Due Diligence Analyzer
Hybrid approach: rule-based scoring engine + FLAN-T5-small text generation.
No API keys required. Runs entirely locally.
"""

import json
import re
import time
import os
import sys

# ─── Scoring Engine (Rule-Based, Always Works) ────────────────────────────

def score_team(data):
    """Score the team (0-100) based on team_size, founders_background."""
    score = 50  # baseline

    team_size = 0
    try:
        team_size = int(data.get("team_size", 0))
    except (ValueError, TypeError):
        pass

    if team_size >= 50:
        score += 25
    elif team_size >= 20:
        score += 20
    elif team_size >= 10:
        score += 15
    elif team_size >= 5:
        score += 10
    elif team_size >= 2:
        score += 5

    founders = (data.get("founders_background", "") or "").lower()
    keywords = {
        "previous startup": 10, "exited": 15, "ipo": 15,
        "stanford": 5, "harvard": 5, "mit": 5, "phd": 8,
        "mba": 5, "faang": 8, "google": 5, "microsoft": 5,
        "amazon": 5, "meta": 5, "apple": 5, "y Combinator": 10,
        "techstars": 8, "series": 5, "founder": 5, "cto": 5,
        "vp of": 5, "director of": 3
    }
    for kw, pts in keywords.items():
        if kw in founders:
            score += pts

    return min(100, max(10, score))


def score_market(data):
    """Score market potential (0-100) based on industry, stage."""
    score = 50

    industry = (data.get("industry", "") or "").lower()
    industry_scores = {
        "fintech": 5, "healthtech": 5, "saas": 8, "ai": 10,
        "ml": 10, "enterprise": 5, "cleantech": 5, "biotech": 5,
        "edtech": 3, "ecommerce": 3, "marketplace": 5, "gaming": 2,
        "crypto": 2, "blockchain": 2, "robotics": 5, "space": 5,
        "defense": 5, "proptech": 3, "legaltech": 3, "hrtech": 3
    }
    for ind, pts in industry_scores.items():
        if ind in industry:
            score += pts

    stage = (data.get("stage", "") or "").lower()
    stage_scores = {
        "idea": -10, "pre-seed": -5, "seed": 0,
        "series a": 10, "series b": 15, "series c": 20
    }
    for st, pts in stage_scores.items():
        if st in stage:
            score += pts

    description = (data.get("description", "") or "")
    if len(description) > 200:
        score += 5
    if len(description) > 400:
        score += 3

    return min(100, max(5, score))


def score_product(data):
    """Score product quality (0-100) based on description, solution, unique_advantage."""
    score = 50

    for field in ["description", "solution", "unique_advantage"]:
        text = (data.get(field, "") or "")
        if len(text) > 100:
            score += 5
        if len(text) > 300:
            score += 3
        # Check for specificity
        if any(c in text for c in ["%", "$", "x", ">"]) :
            score += 3

    problem = (data.get("problem_solved", "") or "")
    if len(problem) > 50:
        score += 5
    if "pain" in problem.lower() or "problem" in problem.lower():
        score += 3

    website = (data.get("website", "") or "")
    if website and len(website) > 5:
        score += 5

    return min(100, max(5, score))


def score_traction(data):
    """Score traction (0-100) based on traction text, MRR, stage."""
    score = 40

    traction_text = (data.get("traction", "") or "").lower()
    keywords = {
        "user": 5, "customer": 5, "revenue": 10, "mrr": 10,
        "arr": 15, "growth": 8, "month": 5, "year": 3,
        "partnership": 5, "pilot": 5, "contract": 5,
        "waiting list": 3, "beta": 3, "live": 5,
        "download": 3, "active": 5, "retention": 8,
        "cohort": 5, "unit economics": 8
    }
    for kw, pts in keywords.items():
        if kw in traction_text:
            score += pts

    mrr = (data.get("current_mrr", "") or "").lower()
    mrr_match = re.search(r'(\d+\.?\d*)\s*(k|m|million|thousand)?', mrr.replace("$", ""))
    if mrr_match:
        val = float(mrr_match.group(1))
        mult = mrr_match.group(2) or ""
        if mult in ("m", "million"):
            val *= 1000
        elif mult in ("k", "thousand"):
            pass
        if val >= 100:
            score += 20
        elif val >= 50:
            score += 15
        elif val >= 10:
            score += 10
        elif val >= 1:
            score += 5

    stage = (data.get("stage", "") or "").lower()
    if "series" in stage:
        score += 10

    return min(100, max(5, score))


def score_financials(data):
    """Score financial health (0-100)."""
    score = 45

    revenue_model = (data.get("revenue_model", "") or "").lower()
    rv_scores = {
        "subscription": 10, "saas": 10, "recurring": 8,
        "marketplace": 5, "transaction": 5, "enterprise": 8,
        "advertising": 2, "freemium": 3, "usage-based": 8
    }
    for rv, pts in rv_scores.items():
        if rv in revenue_model:
            score += pts

    mrr = (data.get("current_mrr", "") or "").lower()
    if mrr and mrr != "none" and mrr != "0" and mrr != "n/a":
        score += 5

    funding = (data.get("funding_sought", "") or "")
    if funding:
        score += 5

    return min(100, max(5, score))


def score_competition(data):
    """Score competitive position (0-100). Higher = better positioned."""
    score = 55

    competitors = (data.get("competitors", "") or "")
    comp_list = [c.strip() for c in competitors.split(",") if c.strip()]
    num_comps = len(comp_list)

    if num_comps == 0:
        score -= 10  # No competitors could mean no market
    elif num_comps <= 2:
        score += 10  # Few competitors = good position
    elif num_comps <= 5:
        score += 5
    elif num_comps > 10:
        score -= 5  # Very crowded

    advantage = (data.get("unique_advantage", "") or "")
    if len(advantage) > 50:
        score += 8
    if len(advantage) > 150:
        score += 5

    return min(100, max(5, score))


def generate_overall_scores(data):
    """Generate all scores using rule-based engine."""
    scores = {
        "team": score_team(data),
        "market": score_market(data),
        "product": score_product(data),
        "traction": score_traction(data),
        "financials": score_financials(data),
        "competition": score_competition(data)
    }
    overall = int(sum(scores.values()) / len(scores))
    return overall, scores


def get_score_explanation(dimension, data, score):
    """Return a one-line explanation for each dimension."""
    explanations = {
        "team": f"Team size and founder background indicate {'strong' if score >= 65 else 'moderate' if score >= 40 else 'early-stage'} execution capability.",
        "market": f"Market analysis shows {'attractive' if score >= 65 else 'developing' if score >= 40 else 'nascent'} market conditions in their sector.",
        "product": f"The product and solution description suggests {'well-defined' if score >= 65 else 'developing' if score >= 40 else 'early'} product-market fit.",
        "traction": f"Traction indicators show {'strong' if score >= 65 else 'moderate' if score >= 40 else 'limited'} evidence of market adoption.",
        "financials": f"Financial fundamentals appear {'solid' if score >= 65 else 'developing' if score >= 40 else 'early-stage'} based on available data.",
        "competition": f"Competitive positioning analysis reveals {'favorable' if score >= 65 else 'moderate' if score >= 40 else 'challenging'} market dynamics."
    }
    return explanations.get(dimension, "Assessment based on provided data.")


def determine_verdict(overall_score):
    """Determine investment verdict based on overall score."""
    if overall_score >= 75:
        return "Strong Invest"
    elif overall_score >= 60:
        return "Consider"
    elif overall_score >= 40:
        return "Pass"
    return "High Risk"


def generate_verdict_reasoning(overall_score, scores):
    """Generate 2-3 sentence verdict reasoning."""
    strengths = [k for k, v in scores.items() if v >= 65]
    weaknesses = [k for k, v in scores.items() if v < 45]

    verdict = determine_verdict(overall_score)

    if verdict == "Strong Invest":
        return f"This startup demonstrates strong potential with particular strength in {', '.join(strengths[:3])}. The overall score of {overall_score}/100 indicates a compelling opportunity with manageable risk factors."
    elif verdict == "Consider":
        areas = f"strength in {', '.join(strengths[:2])}" if strengths else "some promising aspects"
        concerns = f" and concerns in {', '.join(weaknesses[:2])}" if weaknesses else ""
        return f"This startup shows {areas}{concerns}. At {overall_score}/100, it warrants further due diligence before making an investment decision."
    elif verdict == "Pass":
        concerns = f"weaknesses in {', '.join(weaknesses[:3])}" if weaknesses else "several areas of concern"
        return f"With a score of {overall_score}/100, this startup has significant {concerns}. The current risk profile does not justify investment without substantial changes."
    else:
        return f"At {overall_score}/100, this startup presents high risk across multiple dimensions. Proceed with extreme caution or explore other opportunities."


def generate_swot(scores, data):
    """Generate SWOT analysis based on scores and data."""
    strengths = []
    weaknesses = []
    opportunities = []
    threats = []

    # Strengths (based on high scores)
    if scores["team"] >= 60:
        strengths.append(f"Experienced team with {data.get('team_size', 'N/A')} members")
    if scores["market"] >= 60:
        strengths.append(f"Attractive market positioning in {data.get('industry', 'their')} sector")
    if scores["product"] >= 60:
        strengths.append("Well-defined product solving a clear problem")
    if scores["traction"] >= 60:
        strengths.append("Demonstrated early traction and market validation")
    if scores["financials"] >= 60:
        strengths.append("Sound financial fundamentals and revenue model")
    if scores["competition"] >= 60:
        strengths.append("Strong competitive position with clear differentiation")
    if len(strengths) < 3:
        strengths.append(f"Clear value proposition in {data.get('industry', 'target market')}")

    # Weaknesses
    if scores["team"] < 50:
        weaknesses.append("Team may need additional senior or domain expertise")
    if scores["market"] < 50:
        weaknesses.append("Market positioning needs further validation")
    if scores["product"] < 50:
        weaknesses.append("Product definition requires greater specificity")
    if scores["traction"] < 50:
        weaknesses.append("Limited traction evidence — more customer validation needed")
    if scores["financials"] < 50:
        weaknesses.append("Financial model needs development and testing")
    if scores["competition"] < 50:
        weaknesses.append("Competitive differentiation is unclear")
    if len(weaknesses) < 2:
        weaknesses.append("More detailed financial projections required for thorough assessment")

    # Opportunities
    opportunities.append("Expand into adjacent market verticals")
    opportunities.append("Develop strategic partnerships for distribution")
    opportunities.append("Leverage AI/automation for operational efficiency")
    if scores["market"] >= 50:
        opportunities.append(f"Capitalize on growing {data.get('industry', 'market')} demand")
    if len(opportunities) < 3:
        opportunities.append("Explore international market expansion")

    # Threats
    threats.append("Market conditions and economic uncertainty")
    threats.append("Potential new entrants in the space")
    if scores["competition"] < 60:
        threats.append("Existing competitors with more resources")
    if scores["financials"] < 50:
        threats.append("Capital constraints affecting growth timeline")
    if len(threats) < 3:
        threats.append("Technological disruption risk")

    return strengths[:5], weaknesses[:5], opportunities[:5], threats[:5]


def generate_market_analysis(data):
    """Generate market analysis based on industry and stage."""
    industry = (data.get("industry", "Technology") or "")
    stage = (data.get("stage", "Seed") or "")

    market_sizes = {
        "fintech": "$150B+", "healthtech": "$250B+", "saas": "$200B+",
        "ai": "$100B+", "ml": "$100B+", "enterprise": "$300B+",
        "cleantech": "$50B+", "biotech": "$200B+", "edtech": "$50B+",
        "ecommerce": "$500B+", "marketplace": "$100B+", "gaming": "$200B+"
    }
    market_size = "$100B+"
    for ind, size in market_sizes.items():
        if ind in industry.lower():
            market_size = size
            break

    return {
        "market_size": market_size,
        "growth_rate": "15-25% CAGR",
        "maturity": "Growth" if "seed" in stage.lower() else "Established",
        "competition_level": "Medium"
    }


def generate_assessments(scores, data):
    """Generate assessment paragraphs."""
    team = (data.get("founders_background", "") or "")
    team_assessment = (
        f"The team comprises approximately {data.get('team_size', 'N/A')} members. "
        f"{'The founders bring relevant industry experience.' if len(team) > 20 else 'Additional information about founder background would strengthen the assessment.'} "
        f"The team {'appears well-rounded' if scores['team'] >= 60 else 'may benefit from additional hires in key areas'} "
        f"for building and scaling the business."
    )

    product_assessment = (
        f"The company addresses {data.get('problem_solved', 'a market need')[:100]} "
        f"through {data.get('solution', 'their solution')[:100]}. "
        f"The product {'has clear differentiation' if scores['product'] >= 60 else 'needs stronger differentiation'} "
        f"in the {data.get('industry', 'target')} market."
    )

    financial_assessment = (
        f"Revenue is driven by a {data.get('revenue_model', 'business')} model. "
        f"{'With ' + data.get('current_mrr', '') + ' in MRR, the company shows revenue traction.' if data.get('current_mrr') and data.get('current_mrr') != 'None' else 'The company is in early revenue stages.'} "
        f"Financial planning {'appears reasonable' if scores['financials'] >= 50 else 'requires more detailed modeling'} "
        f"for the current growth stage."
    )

    return team_assessment, product_assessment, financial_assessment


def generate_red_flags(scores, data):
    """Generate red flags based on data patterns."""
    flags = []
    founders = (data.get("founders_background", "") or "").lower()
    description = (data.get("description", "") or "").lower()
    risks = (data.get("risks", "") or "")

    if not founders or len(founders) < 20:
        flags.append("Limited founder background information provided — raises governance concerns")

    if not description or len(description) < 100:
        flags.append("Vague business description — may indicate unclear value proposition")

    competitors = (data.get("competitors", "") or "")
    if not competitors.strip():
        flags.append("No competitors listed — either unaware of market landscape or no market exists")

    if scores["financials"] < 35:
        flags.append("Weak financial fundamentals — high risk of capital depletion")

    if risks:
        if "lawsuit" in risks.lower() or "legal" in risks.lower():
            flags.append("Legal/regulatory risks identified that could impact operations")
        if "competition" in risks.lower():
            flags.append("Management acknowledges significant competitive threats")

    return flags


def generate_recommendations(scores, data):
    """Generate recommended due diligence steps."""
    steps = [
        "Conduct customer reference calls (minimum 5 references)",
        "Review detailed financial statements and unit economics",
        "Verify founder backgrounds and previous venture history",
        "Assess technology/IP through technical due diligence",
        "Evaluate competitive landscape with detailed market analysis"
    ]
    if scores["team"] < 50:
        steps.append("Plan for key executive hires to fill experience gaps")
    if scores["financials"] < 50:
        steps.append("Build detailed financial model with 3-year projections")
    if scores["traction"] < 50:
        steps.append("Review customer acquisition metrics and retention data")

    return steps


def generate_comparables(scores, data):
    """Generate comparable companies."""
    industry = (data.get("industry", "") or "").lower()
    stage = (data.get("stage", "") or "").lower()

    comparables_map = {
        "fintech": ["Stripe", "Plaid", "Adyen"],
        "healthtech": ["Oscar Health", "Zocdoc", "Proteus Digital Health"],
        "saas": ["Salesforce", "HubSpot", "Atlassian"],
        "ai": ["OpenAI", "Anthropic", "Hugging Face"],
        "ml": ["OpenAI", "Anthropic", "Hugging Face"],
        "ecommerce": ["Shopify", "BigCommerce", "Magento"],
        "enterprise": ["Microsoft", "Oracle", "SAP"],
        "edtech": ["Coursera", "Udemy", "Duolingo"],
        "marketplace": ["Airbnb", "Uber", "Etsy"],
        "gaming": ["Roblox", "Unity", "Epic Games"],
        "biotech": ["Moderna", "BioNTech", "CRISPR Therapeutics"],
        "cleantech": ["Tesla", "Enphase Energy", "Sunrun"],
        "crypto": ["Coinbase", "Circle", "Chainlink"],
        "blockchain": ["Coinbase", "Circle", "Chainlink"],
    }

    comparables = ["Industry benchmark companies"]
    for ind, comps in comparables_map.items():
        if ind in industry:
            comparables = comps
            break

    return comparables


def generate_valuation(stage):
    """Generate suggested valuation range based on stage."""
    stage_lower = (stage or "seed").lower()
    valuations = {
        "idea": "$500K - $2M",
        "pre-seed": "$2M - $5M",
        "seed": "$5M - $15M",
        "series a": "$15M - $40M",
        "series b": "$40M - $100M",
        "series c": "$100M - $500M"
    }
    for s, v in valuations.items():
        if s in stage_lower:
            return v
    return "$5M - $15M (estimated)"


# ─── FLAN-T5 Text Generation (Enhanced Narratives) ────────────────────────

def _get_text_generator():
    """
    Lazily load the FLAN-T5-small model.
    Returns None if transformers/torch not installed.
    """
    try:
        from transformers import pipeline
        import torch

        gen = pipeline(
            "text2text-generation",
            model="google/flan-t5-small",
            device=-1,  # CPU
            max_length=256,
            do_sample=True,
            temperature=0.7,
            top_p=0.9
        )
        return gen
    except Exception as e:
        print(f"  [analyzer] Text generator unavailable: {e}", file=sys.stderr)
        return None


def _generate_with_ai(system_prompt: str) -> str:
    """Try to generate text using FLAN-T5. Returns empty string on failure."""
    try:
        gen = _get_text_generator()
        if gen is None:
            return ""
        result = gen(system_prompt, max_new_tokens=200, do_sample=True)[0]["generated_text"]
        return result.strip()
    except Exception as e:
        print(f"  [analyzer] AI generation failed: {e}", file=sys.stderr)
        return ""


def enhance_with_ai(data, scores, overall_score):
    """
    Use FLAN-T5 to generate enhanced narrative text for the report.
    Falls back gracefully to rule-based content if AI unavailable.
    """
    company_name = data.get("company_name", "the startup")
    industry = data.get("industry", "technology")
    stage = data.get("stage", "early-stage")

    # Try AI generation for executive summary
    prompt = (
        f"Write a 2-sentence investment summary for {company_name}, "
        f"a {industry} company at {stage} stage. Score: {overall_score}/100. "
        f"Focus on key strengths and risks."
    )
    ai_exec_summary = _generate_with_ai(prompt)

    return {
        "ai_generated_summary": ai_exec_summary,
        "ai_enhanced": bool(ai_exec_summary)
    }


# ─── Main Analysis Function ──────────────────────────────────────────────

def analyze_startup(data: dict) -> dict:
    """
    Main analysis function. Takes startup data, returns full report.
    Hybrid approach: rule-based scoring + optional AI narratives.
    """
    start_time = time.time()
    company_name = data.get("company_name", "Unknown Company")
    stage = data.get("stage", "Seed")

    # Generate scores
    overall_score, scores = generate_overall_scores(data)
    verdict = determine_verdict(overall_score)

    # Generate all content
    score_explanations = {
        k: get_score_explanation(k, data, v) for k, v in scores.items()
    }
    strengths, weaknesses, opportunities, threats = generate_swot(scores, data)
    market_analysis = generate_market_analysis(data)
    team_assessment, product_assessment, financial_assessment = generate_assessments(scores, data)
    red_flags = generate_red_flags(scores, data)
    recommendations = generate_recommendations(scores, data)
    comparables = generate_comparables(scores, data)
    valuation = generate_valuation(stage)

    # Try AI enhancement
    ai = enhance_with_ai(data, scores, overall_score)

    # Risk level
    if overall_score >= 70:
        risk_level = "Low"
    elif overall_score >= 55:
        risk_level = "Medium"
    elif overall_score >= 40:
        risk_level = "High"
    else:
        risk_level = "Very High"

    # Exit potential
    if overall_score >= 65:
        exit_potential = "Strong — multiple exit paths likely (acquisition, IPO)"
    elif overall_score >= 45:
        exit_potential = "Moderate — acquisition is possible with strong execution"
    else:
        exit_potential = "Uncertain — significant execution required for any exit"

    # Investment suitability
    if verdict == "Strong Invest":
        suitability = "Suitable for most investor types seeking growth-stage opportunities"
    elif verdict == "Consider":
        suitability = "Suitable for investors with sector expertise who can add value"
    elif verdict == "Pass":
        suitability = "Not currently recommended — revisit after key milestones"
    else:
        suitability = "High-risk — suitable only for specialized investors with high risk tolerance"

    return {
        "success": True,
        "company": company_name,
        "overall_score": overall_score,
        "investment_verdict": verdict,
        "verdict_reasoning": generate_verdict_reasoning(overall_score, scores),
        "scores": scores,
        "scoreExplanations": score_explanations,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "red_flags": red_flags,
        "opportunities": opportunities,
        "threats": threats,
        "market_analysis": market_analysis,
        "team_assessment": team_assessment,
        "product_assessment": product_assessment,
        "financial_assessment": financial_assessment,
        "recommended_due_diligence_steps": recommendations,
        "comparable_companies": comparables,
        "suggested_valuation_range": valuation,
        "exit_potential": exit_potential,
        "risk_level": risk_level,
        "investment_suitability": suitability,
        "ai_enhanced": ai["ai_enhanced"],
        "analysis_time": f"{time.time() - start_time:.1f}s"
    }
