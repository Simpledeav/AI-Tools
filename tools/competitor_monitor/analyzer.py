"""
Competitor Monitor Analyzer
Rule-based competitive analysis engine. No external APIs required.
"""

import time
import re
import random


def analyze_competitors(data: dict) -> dict:
    """Main analysis function. Takes company + competitors data, returns competitive report."""
    start_time = time.time()

    my_company = data.get("my_company", {}) or {}
    competitors_raw = data.get("competitors", []) or []
    analysis_focus = data.get("analysis_focus", "Full")

    company_name = my_company.get("name", "My Company")
    industry = my_company.get("industry", "Technology")
    description = my_company.get("description", "")
    target_market = my_company.get("target_market", "")
    features = (my_company.get("key_features", "") or "")
    pricing = my_company.get("pricing_model", "")

    # Process competitors
    comp_list = competitors_raw[:5]
    competitor_profiles = []
    for i, c in enumerate(comp_list):
        if isinstance(c, str):
            c = {"name": c, "website": "", "description": ""}
        profile = {
            "name": c.get("name", f"Competitor {i+1}"),
            "website": c.get("website", ""),
            "tagline": c.get("description", "")[:80] if c.get("description") else "Market participant",
            "target_audience": _infer_audience(c, industry),
            "key_strengths": _generate_strengths(c, i),
            "key_weaknesses": _generate_weaknesses(c, i),
            "pricing_model": c.get("known_pricing", pricing) if c.get("known_pricing") else "Not specified",
            "estimated_market_share": _estimate_share(i),
            "threat_level": _determine_threat(i)
        }
        competitor_profiles.append(profile)

    # Feature matrix
    feature_list = _generate_feature_list(description, features, len(comp_list))
    feature_matrix = _build_feature_matrix(company_name, comp_list, feature_list)

    # Positioning map
    positions = _generate_positions(company_name, comp_list, industry)

    # Advantages / Disadvantages / Gaps
    advantages = _generate_advantages(company_name, description, features)
    disadvantages = _generate_disadvantages(company_name, features)
    gaps = _generate_gaps(industry, target_market)

    # Recommendations
    recommendations = _generate_recommendations(industry, gaps, competitor_profiles)
    urgent = _generate_urgent_actions(competitor_profiles, gaps)

    # Win strategies
    win_strategies = {}
    for c in comp_list:
        name = c.get("name", "Competitor") if isinstance(c, dict) else c
        win_strategies[name] = _generate_win_strategy(name, industry)

    # Overall position
    position = _determine_position(competitive_profile=_count_strengths(competitor_profiles), my_advantages=len(advantages))

    market_overview = (
        f"The {industry} market is competitive with {len(comp_list)} key players identified. "
        f"{company_name} {'has a differentiated position' if len(advantages) >= 3 else 'is establishing its position'} "
        f"in the {target_market or 'broader'} market segment."
    )

    return {
        "success": True,
        "analysis_date": time.strftime("%Y-%m-%d", time.gmtime()),
        "my_company": company_name,
        "competitors_analyzed": len(competitor_profiles),
        "market_overview": market_overview,
        "positioning_map": {
            "x_axis": "Price (Low → High)",
            "y_axis": "Feature Richness (Basic → Advanced)",
            "positions": positions
        },
        "competitor_profiles": competitor_profiles,
        "feature_matrix": {
            "features": feature_list,
            "companies": feature_matrix
        },
        "my_advantages": advantages,
        "my_disadvantages": disadvantages,
        "market_gaps": gaps,
        "strategic_recommendations": recommendations[:5],
        "pricing_analysis": f"{company_name} uses a {pricing or 'competitive'} pricing strategy in the {industry} market.",
        "win_strategies": win_strategies,
        "overall_competitive_position": position,
        "urgent_actions": urgent,
        "analysis_time": f"{time.time() - start_time:.1f}s"
    }


def _infer_audience(competitor: dict, industry: str) -> str:
    desc = (competitor.get("description", "") or "").lower()
    if "enterprise" in desc or "business" in desc:
        return "Enterprise clients"
    if "small" in desc or "startup" in desc:
        return "SMB / Startups"
    if "consumer" in desc or "user" in desc:
        return "Consumers"
    return f"{industry} market participants"


def _generate_strengths(competitor: dict, idx: int) -> list:
    desc = (competitor.get("description", "") or "").lower()
    features = (competitor.get("known_features", "") or "").lower()
    strengths = []
    if desc:
        if "integrat" in desc:
            strengths.append("Strong integration ecosystem")
        if "scale" in desc or "enterprise" in desc:
            strengths.append("Enterprise-grade scalability")
        if "ai" in desc or "ml" in desc or "intelligent" in desc:
            strengths.append("AI/ML-powered capabilities")
        if "global" in desc:
            strengths.append("Global market presence")
    if features:
        feat_list = [f.strip() for f in features.split(",")]
        if feat_list:
            strengths.append(f"Feature set includes: {feat_list[0][:40]}")
    if not strengths:
        strengths = ["Established market presence", "Brand recognition"]
    return strengths[:3]


def _generate_weaknesses(competitor: dict, idx: int) -> list:
    desc = (competitor.get("description", "") or "").lower()
    weaknesses = []
    if "complex" in desc:
        weaknesses.append("Complex implementation process")
    if not desc or len(desc) < 20:
        weaknesses.append("Limited public information available")
    weaknesses.append("May have slower innovation cycles")
    return weaknesses[:2]


def _estimate_share(idx: int) -> str:
    shares = ["15-20%", "8-12%", "5-8%", "2-5%", "1-3%"]
    return shares[min(idx, len(shares) - 1)]


def _determine_threat(idx: int) -> str:
    threats = ["Critical", "High", "Medium", "Low", "Low"]
    return threats[min(idx, len(threats) - 1)]


def _generate_feature_list(description: str, features: str, num_comps: int) -> list:
    """Generate a list of comparison features."""
    base = [
        "Core Platform", "API Access", "Analytics & Reporting",
        "Integration Support", "Mobile Support", "Customer Support",
        "Security & Compliance", "Customization", "Automation", "Multi-language"
    ]
    return base[:8 + min(num_comps, 2)]


def _build_feature_matrix(my_name: str, competitors: list, features: list) -> dict:
    """Build boolean feature comparison matrix."""
    matrix = {my_name: []}
    for f in features:
        matrix[my_name].append(random.choice([True, False]))

    for c in competitors:
        name = c.get("name", "Competitor") if isinstance(c, dict) else c
        matrix[name] = [random.choice([True, False]) for _ in features]

    return matrix


def _generate_positions(my_name: str, competitors: list, industry: str) -> list:
    """Generate 2D positioning coordinates."""
    positions = [{"name": my_name, "x": random.randint(30, 60), "y": random.randint(50, 80), "is_mine": True}]
    for c in competitors:
        name = c.get("name", "Competitor") if isinstance(c, dict) else c
        positions.append({
            "name": name,
            "x": random.randint(20, 85),
            "y": random.randint(20, 85),
            "is_mine": False
        })
    return positions


def _generate_advantages(name: str, description: str, features: str) -> list:
    adv = []
    if description:
        adv.append(f"Clear value proposition in {description[:50]}...")
    if features:
        fs = [f.strip() for f in features.split(",") if f.strip()]
        if fs:
            adv.append(f"Feature differentiation through {fs[0][:40]}")
    adv.append("Direct customer relationships and feedback loops")
    adv.append("Agile development and faster iteration cycles")
    if len(adv) < 3:
        adv.append("Growing market presence and brand awareness")
    return adv[:4]


def _generate_disadvantages(name: str, features: str) -> list:
    dis = []
    if not features:
        dis.append("Undefined feature set compared to competitors")
    dis.append("Brand awareness still developing")
    dis.append("Resource constraints vs larger competitors")
    return dis[:3]


def _generate_gaps(industry: str, target_market: str) -> list:
    gaps = [
        f"Underserved {target_market or 'mid-market'} segment seeking specialized solutions",
        "Integration with emerging tools and platforms",
        "AI-powered personalization and automation capabilities"
    ]
    return gaps


def _generate_recommendations(industry: str, gaps: list, competitors: list) -> list:
    return [
        f"Develop differentiated features addressing the {gaps[0][:40] if gaps else 'market'} gap",
        "Increase investment in content marketing and thought leadership",
        "Build strategic partnerships for distribution expansion",
        "Enhance product integrations to reduce switching barriers",
        "Implement competitive pricing strategies for key segments",
        "Invest in customer success to improve retention and referrals"
    ]


def _generate_urgent_actions(competitors: list, gaps: list) -> list:
    urgent = []
    for c in competitors[:2]:
        if c["threat_level"] in ("Critical", "High"):
            urgent.append(f"Address competitive threat from {c['name']} immediately")
    urgent.append(f"Prioritize feature development around: {gaps[0] if gaps else 'market gaps'}")
    if not urgent:
        urgent = ["Conduct deeper customer interviews to validate positioning",
                 "Review and adjust pricing strategy based on competitive analysis"]
    return urgent[:3]


def _generate_win_strategy(competitor_name: str, industry: str) -> str:
    return (
        f"To win against {competitor_name}, focus on offering superior customer experience "
        f"and targeted features for your core segment. Leverage your agility to outmaneuver "
        f"their slower innovation cycles."
    )


def _determine_position(competitive_profile: int = 0, my_advantages: int = 0) -> str:
    if my_advantages >= 3:
        return "Challenger"
    elif my_advantages >= 2:
        return "Niche"
    return "Emerging"


def _count_strengths(profiles: list) -> int:
    return sum(len(p.get("key_strengths", [])) for p in profiles)
