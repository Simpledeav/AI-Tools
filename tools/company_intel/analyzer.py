"""
Company Intelligence Report Generator
Rule-based company research engine producing structured intelligence reports.
No external APIs required.
"""

import time
import re


def generate_report(data: dict) -> dict:
    """Main company intelligence report generator."""
    start_time = time.time()

    company_name = data.get("company_name", "")
    website = data.get("website", "")
    industry = data.get("industry", "")
    description = data.get("description", "")
    founded = data.get("founded_year", "")
    location = data.get("location", "")
    employees = data.get("employees", "")
    revenue = data.get("revenue", "")
    funding = data.get("funding_stage", "")
    competitors_text = data.get("competitors", "")
    products = data.get("products", "")

    if not company_name:
        return {"success": False, "error": "Company name is required"}

    # Generate all sections
    overview = _generate_overview(company_name, description, industry, founded, location)
    market_position = _analyze_market_position(industry, description, employees, revenue)
    financial_health = _analyze_financial_health(funding, revenue, employees)
    swot = _generate_swot(company_name, description, industry, market_position)
    competitive_landscape = _analyze_competitive_landscape(company_name, competitors_text, industry)
    products_services = _analyze_products(products, description)
    growth_signals = _detect_growth_signals(description, funding, employees)
    risk_factors = _identify_risks(industry, funding, description)
    recommendations = _generate_recommendations(market_position, financial_health, risk_factors, industry)

    # Overall assessment
    strengths_count = len(swot.get("strengths", []))
    weaknesses_count = len(swot.get("weaknesses", []))
    growth_count = len(growth_signals)
    risk_count = len(risk_factors)
    health_score = financial_health.get("score", 50)

    return {
        "success": True,
        "company_name": company_name,
        "report_generated": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
        "overview": overview,
        "market_position": market_position,
        "financial_health": financial_health,
        "swot": swot,
        "competitive_landscape": competitive_landscape,
        "products_services": products_services,
        "growth_signals": growth_signals,
        "risk_factors": risk_factors,
        "recommendations": recommendations[:6],
        "company_health_score": health_score,
        "analysis_time": f"{time.time() - start_time:.1f}s"
    }


def _generate_overview(name: str, description: str, industry: str, founded: str, location: str) -> dict:
    """Generate company overview."""
    if not description:
        description = f"{name} operates in the {industry or 'technology'} sector."

    overview_text = f"{name} is a company operating in the {industry or 'various'} sector"
    if location:
        overview_text += f", headquartered in {location}"
    if founded:
        overview_text += f" founded in {founded}"
    overview_text += "."

    return {
        "summary": overview_text,
        "description": description[:300],
        "founded": founded or "Not specified",
        "headquarters": location or "Not specified",
        "industry": industry or "General",
        "maturity": _determine_maturity(founded),
        "employee_estimate": "Unknown"
    }


def _determine_maturity(founded: str) -> str:
    if not founded:
        return "Unknown"
    try:
        year = int(re.sub(r'[^0-9]', '', founded)[:4])
        age = 2026 - year
        if age >= 20: return "Mature"
        if age >= 10: return "Growth Stage"
        if age >= 5: return "Scale-up"
        if age >= 2: return "Early Stage"
        return "Startup"
    except (ValueError, IndexError):
        return "Unknown"


def _analyze_market_position(industry: str, description: str, employees: str, revenue: str) -> dict:
    """Analyze market position."""
    signals = []
    score = 55

    desc_lower = description.lower()
    if any(w in desc_lower for w in ["leader", "leading", "top", "largest", "#1"]):
        signals.append("Market leadership claims")
        score += 20
    if any(w in desc_lower for w in ["growing", "rapid", "expand", "scale"]):
        signals.append("Growth-oriented positioning")
        score += 10
    if any(w in desc_lower for w in ["innovative", "patent", "proprietary", "unique"]):
        signals.append("Innovation-focused positioning")
        score += 10
    if any(w in desc_lower for w in ["global", "international", "worldwide"]):
        signals.append("Global market presence")
        score += 10

    # Employee-based
    if employees:
        try:
            emp_count = int(re.sub(r'[^0-9]', '', employees))
            if emp_count >= 1000: score += 10
            elif emp_count >= 100: score += 5
        except ValueError:
            pass

    return {
        "score": min(100, score),
        "positioning_signals": signals or ["Standard market positioning"],
        "estimated_size": _estimate_size(industry, employees),
        "description": f"Market position appears {'strong' if score >= 60 else 'developing'}"
    }


def _estimate_size(industry: str, employees: str) -> str:
    if employees:
        try:
            emp = int(re.sub(r'[^0-9]', '', employees))
            if emp >= 10000: return "Large Enterprise (10,000+)"
            if emp >= 1000: return "Mid-size (1,000-10,000)"
            if emp >= 100: return "Small (100-1,000)"
            return "Micro (< 100)"
        except ValueError:
            pass
    return "Not enough data"


def _analyze_financial_health(funding: str, revenue: str, employees: str) -> dict:
    """Analyze financial health signals."""
    score = 50
    signals = []

    if funding:
        funding_lower = funding.lower()
        if any(w in funding_lower for w in ["series", "venture", "seed"]):
            signals.append("Venture-backed")
            score += 15
        if any(w in funding_lower for w in ["profitable", "positive", "ebitda"]):
            signals.append("Profitable / positive unit economics")
            score += 20
        if any(w in funding_lower for w in ["ipo", "public", "listed"]):
            signals.append("Public company (transparent financials)")
            score += 15
        if any(w in funding_lower for w in ["series a", "series b"]):
            signals.append("Growth stage funding")
            score += 10
        if any(w in funding_lower for w in ["series c", "series d", "late"]):
            signals.append("Late-stage / well-capitalized")
            score += 15

    if revenue:
        rev_lower = revenue.lower()
        if any(w in rev_lower for w in ["million", "billion"]):
            signals.append("Significant revenue generation")
            score += 10

    return {
        "score": min(100, score),
        "funding_status": funding or "Unknown",
        "revenue_indication": revenue or "Not disclosed",
        "signals": signals or ["No financial data available for analysis"],
        "assessment": "Healthy" if score >= 70 else ("Stable" if score >= 45 else "Needs Review")
    }


def _generate_swot(name: str, description: str, industry: str, market: dict) -> dict:
    """Generate SWOT analysis."""
    desc_lower = description.lower()

    strengths = ["Dedicated team and organizational knowledge"]
    if any(w in desc_lower for w in ["patent", "proprietary", "unique"]):
        strengths.append("Proprietary technology or IP")
    if any(w in desc_lower for w in ["leader", "leading", "top"]):
        strengths.append("Established market presence")
    if any(w in desc_lower for w in ["customer", "client", "user"]):
        strengths.append("Customer-focused approach")
    if market["score"] >= 60:
        strengths.append("Strong market positioning")

    weaknesses = ["Limited public information for comprehensive analysis"]
    if not description:
        weaknesses.append("Undefined or unclear value proposition")
    if market.get("score", 50) < 50:
        weaknesses.append("Developing market presence")

    opportunities = [
        f"Growing {industry or 'target'} market segment",
        "Digital transformation driving demand for solutions",
        "Potential for geographic and vertical expansion"
    ]

    threats = [
        "Competitive market with established players",
        "Rapid technology changes requiring continuous innovation",
        "Potential economic headwinds affecting spending"
    ]

    return {
        "strengths": strengths,
        "weaknesses": weaknesses,
        "opportunities": opportunities,
        "threats": threats
    }


def _analyze_competitive_landscape(name: str, competitors_text: str, industry: str) -> dict:
    """Analyze competitive landscape."""
    if competitors_text:
        comps = [c.strip() for c in competitors_text.split(",") if c.strip()]
    else:
        comps = []

    return {
        "competitors_identified": len(comps),
        "competitors": comps[:8] if comps else ["No competitors specified"],
        "competitive_intensity": "High" if len(comps) >= 5 else ("Medium" if len(comps) >= 2 else "Low"),
        "description": f"Competitive landscape includes {len(comps) or 'unknown number of'} players"
    }


def _analyze_products(products: str, description: str) -> dict:
    """Analyze products and services."""
    if not products:
        return {
            "products_list": ["Not specified"],
            "has_multiple_products": False,
            "description": "Product information not provided"
        }

    prod_list = [p.strip() for p in products.split(",") if p.strip()]
    return {
        "products_list": prod_list[:6],
        "has_multiple_products": len(prod_list) > 1,
        "description": f"Offers {len(prod_list)} product(s)/service(s)"
    }


def _detect_growth_signals(description: str, funding: str, employees: str) -> list:
    """Detect growth signals from available data."""
    signals = []
    desc_lower = description.lower()
    funding_lower = funding.lower()

    if any(w in desc_lower for w in ["growing", "growth", "expand", "scaling"]):
        signals.append("Organic growth indicated in company description")
    if any(w in desc_lower for w in ["launch", "new", "upcoming", "soon"]):
        signals.append("New product launches or expansions")
    if any(w in desc_lower for w in ["partner", "alliance", "integration"]):
        signals.append("Strategic partnerships or integrations")
    if any(w in funding_lower for w in ["series", "seed", "round", "raised"]):
        signals.append("Recent funding round (growth indicator)")
    if employees:
        signals.append("Active hiring / team growth")

    if not signals:
        signals.append("Insufficient data to detect growth signals")

    return signals


def _identify_risks(industry: str, funding: str, description: str) -> list:
    """Identify potential risk factors."""
    risks = []
    desc_lower = description.lower()
    funding_lower = funding.lower()

    if not funding or funding_lower in ("unknown", "", "none", "n/a"):
        risks.append("Funding status unknown — may indicate early stage or bootstrap")
    if industry and industry.lower() in ("crypto", "blockchain", "fintech", "healthcare", "biotech"):
        risks.append(f"Highly regulated industry ({industry}) — compliance risk")
    if not description:
        risks.append("Limited public information available")
    if any(w in desc_lower for w in ["restructuring", "layoff", "downsize"]):
        risks.append("Recent restructuring/layoffs indicated")

    if not risks:
        risks.append("No significant risk factors identified from available data")

    return risks


def _generate_recommendations(market: dict, financial: dict, risks: list, industry: str) -> list:
    """Generate strategic recommendations."""
    recs = []
    score = market.get("score", 50) + financial.get("score", 50)

    if score < 80:
        recs.append("Conduct deeper market research to validate competitive positioning")
    if industry:
        recs.append(f"Monitor {industry} market trends and regulatory changes")
    if financial.get("score", 50) < 50:
        recs.append("Review financial health and funding strategy")
    recs.append("Develop a clear differentiation strategy against competitors")
    recs.append("Invest in brand awareness and thought leadership")
    recs.append("Explore strategic partnerships for market expansion")

    return recs
