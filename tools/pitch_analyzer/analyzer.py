"""
Pitch Deck Analyzer
Rule-based pitch evaluation engine scoring 6 key dimensions.
No external APIs required.
"""

import time
import re


def analyze_pitch(data: dict) -> dict:
    """Main pitch analysis function."""
    start_time = time.time()

    company_name = data.get("company_name", "")
    problem = data.get("problem", "")
    solution = data.get("solution", "")
    market_size = data.get("market_size", "")
    business_model = data.get("business_model", "")
    traction = data.get("traction", "")
    team = data.get("team", "")
    competitors = data.get("competitors", "")
    ask_amount = data.get("ask_amount", "")
    use_of_funds = data.get("use_of_funds", "")

    # Score each dimension
    dimension_scores = _score_all_dimensions(data)

    # Overall score
    overall = round(sum(dimension_scores.values()) / len(dimension_scores))

    # Assessment
    grade = _grade(overall)
    strengths, weaknesses = _generate_feedback(dimension_scores, data)
    questions = _generate_investor_questions(data, dimension_scores)
    recommendations = _generate_recommendations(dimension_scores, weaknesses, data)

    investment_rating = "High" if overall >= 75 else ("Moderate" if overall >= 50 else "Low")

    return {
        "success": True,
        "company_name": company_name or "Unknown",
        "overall_score": overall,
        "grade": grade,
        "investment_rating": investment_rating,
        "dimension_scores": dimension_scores,
        "strengths": strengths[:4],
        "weaknesses": weaknesses[:4],
        "key_questions": questions[:5],
        "recommendations": recommendations[:5],
        "analysis_time": f"{time.time() - start_time:.1f}s"
    }


def _score_all_dimensions(data: dict) -> dict:
    """Score all 6 pitch dimensions."""

    problem = data.get("problem", "")
    solution = data.get("solution", "")
    market_size = data.get("market_size", "")
    business_model = data.get("business_model", "")
    traction = data.get("traction", "")
    team = data.get("team", "")

    # Problem score
    problem_score = 50
    pw = len(problem.split())
    if pw >= 30: problem_score += 25
    elif pw >= 15: problem_score += 15
    else: problem_score += 5
    if any(w in problem.lower() for w in ["pain", "frustrat", "inefficient", "costly", "time-consum"]):
        problem_score += 15
    if any(w in problem.lower() for w in ["billion", "million", "%", "percent", "market"]):
        problem_score += 10
    problem_score = min(100, max(10, problem_score))

    # Solution score
    solution_score = 50
    sw = len(solution.split())
    if sw >= 30: solution_score += 20
    elif sw >= 15: solution_score += 10
    if any(w in solution.lower() for w in ["ai", "ml", "platform", "automated", "proprietary"]):
        solution_score += 15
    if any(w in solution.lower() for w in ["patent", "unique", "differentiated", "moat"]):
        solution_score += 15
    solution_score = min(100, max(10, solution_score))

    # Market score
    market_score = 50
    mw = len(market_size.split())
    if mw >= 20: market_score += 20
    elif mw >= 10: market_score += 10
    if any(w in market_size.lower() for w in ["billion", "tam", "sam", "addressable"]):
        market_score += 15
    if any(w in market_size.lower() for w in ["growing", "expand", "%", "cagr"]):
        market_score += 15
    market_score = min(100, max(10, market_score))

    # Business model score
    bm_score = 50
    bmw = len(business_model.split())
    if bmw >= 20: bm_score += 20
    elif bmw >= 10: bm_score += 10
    if any(w in business_model.lower() for w in ["subscription", "saas", "recurring", "revenue"]):
        bm_score += 15
    if any(w in business_model.lower() for w in ["margin", "unit economics", "lifetime", "cac", "ltv"]):
        bm_score += 15
    if any(w in business_model.lower() for w in ["freemium", "enterprise", "tier"]):
        bm_score += 5
    bm_score = min(100, max(10, bm_score))

    # Traction score
    traction_score = 50
    tw = len(traction.split())
    if tw >= 25: traction_score += 20
    elif tw >= 10: traction_score += 10
    if any(w in traction.lower() for w in ["revenue", "user", "customer", "sold"]):
        traction_score += 15
    if any(w in traction.lower() for w in ["growth", "month", "year", "arr", "mrr"]):
        traction_score += 15
    if any(w in traction.lower() for w in ["pilot", "partnership", "contract", "enterprise"]):
        traction_score += 10
    traction_score = min(100, max(5, traction_score))

    # Team score
    team_score = 50
    tw2 = len(team.split())
    if tw2 >= 30: team_score += 20
    elif tw2 >= 15: team_score += 10
    if any(w in team.lower() for w in ["founder", "ceo", "cto", "experience", "year"]):
        team_score += 15
    if any(w in team.lower() for w in ["previous", "ex-", "google", "microsoft", "meta", "amazon", "startup", "ipo"]):
        team_score += 15
    if any(w in team.lower() for w in ["phd", "master", "mit", "stanford", "harvard"]):
        team_score += 10
    team_score = min(100, max(5, team_score))

    return {
        "Problem Definition": problem_score,
        "Solution Quality": solution_score,
        "Market Opportunity": market_score,
        "Business Model": bm_score,
        "Traction": traction_score,
        "Team Strength": team_score
    }


def _grade(score: int) -> dict:
    """Convert numerical score to letter grade."""
    if score >= 85: return {"letter": "A", "label": "Outstanding", "color": "#4ade80"}
    if score >= 70: return {"letter": "B", "label": "Strong", "color": "#60a5fa"}
    if score >= 55: return {"letter": "C", "label": "Average", "color": "#fbbf24"}
    if score >= 40: return {"letter": "D", "label": "Weak", "color": "#fb923c"}
    return {"letter": "F", "label": "Needs Work", "color": "#ef4444"}


def _generate_feedback(scores: dict, data: dict) -> tuple:
    """Generate strengths and weaknesses based on dimension scores."""
    strengths = []
    weaknesses = []

    for dim, score in scores.items():
        if score >= 70:
            strengths.append(f"Strong {dim.lower()} score ({score}/100)")
        elif score < 50:
            weaknesses.append(f"Weak {dim.lower()} ({score}/100)")

    # Specific feedback based on content
    if not data.get("problem"):
        weaknesses.append("Problem statement is missing or very brief")
    if not data.get("solution"):
        weaknesses.append("Solution description is missing")
    if not data.get("market_size"):
        weaknesses.append("No market size data provided")
    if not data.get("competitors"):
        weaknesses.append("No competitor analysis mentioned")

    if not strengths:
        strengths.append("Potential identified — more detail needed across all dimensions")

    return strengths, weaknesses


def _generate_investor_questions(data: dict, scores: dict) -> list:
    """Generate key questions an investor would ask."""
    questions = []

    if scores.get("Traction", 0) < 60:
        questions.append("What traction metrics can you share beyond what's listed?")
    if scores.get("Business Model", 0) < 60:
        questions.append("How does the unit economy work? What are customer acquisition costs?")
    if scores.get("Market Opportunity", 0) < 60:
        questions.append("What is your TAM, SAM, and SOM?")
    if scores.get("Team Strength", 0) < 60:
        questions.append("What relevant experience does the founding team bring?")
    if not data.get("use_of_funds"):
        questions.append("How will the investment funds be allocated?")
    if not data.get("competitors"):
        questions.append("Who are your main competitors and what's your competitive advantage?")
    if not data.get("traction"):
        questions.append("What is your current traction or validation?")
    if not data.get("ask_amount"):
        questions.append("What is the specific funding amount you're seeking?")

    if not questions:
        questions.append("What is your 3-year roadmap for the business?")

    return questions


def _generate_recommendations(scores: dict, weaknesses: list, data: dict) -> list:
    """Generate actionable recommendations."""
    recs = []
    for w in weaknesses:
        recs.append(f"Improve {w.lower()}")
    if not data.get("problem") or len(data.get("problem", "").split()) < 20:
        recs.append("Strengthen the problem definition with specific pain points and market data")
    if not data.get("solution") or len(data.get("solution", "").split()) < 20:
        recs.append("Clarify the solution: what makes it unique and defensible?")
    if not data.get("ask_amount"):
        recs.append("Include a clear funding ask with planned allocation")
    recs.append("Add a competitive landscape section showing clear differentiation")
    return recs
