"""
Contract Risk Analyzer
Rule-based contract analysis engine detecting risky clauses.
No external APIs required.
"""

import time
import re


def analyze_contract(data: dict) -> dict:
    """Main contract analysis function."""
    start_time = time.time()

    contract_text = data.get("contract_text", "")
    contract_type = data.get("contract_type", "General")

    if not contract_text or len(contract_text.strip()) < 50:
        return {"success": False, "error": "Contract text is too short (minimum 50 characters)"}

    text = contract_text
    text_lower = text.lower()

    # Run all analyses
    party_analysis = _analyze_parties(text)
    clause_analysis = _analyze_clauses(text, text_lower, contract_type)
    obligation_analysis = _analyze_obligations(text, text_lower)
    risk_analysis = _analyze_risks(text, text_lower)
    term_analysis = _analyze_terms(text, text_lower)

    # Overall risk score (higher = riskier)
    risk_score = risk_analysis["risk_score"]
    overall = _overall_risk(risk_score, clause_analysis, term_analysis)

    # Collect all findings
    all_clauses = clause_analysis["clauses"] + obligation_analysis["clauses"]
    all_issues = []
    for cat in [clause_analysis, risk_analysis, term_analysis, obligation_analysis]:
        all_issues.extend(cat.get("issues", []))

    recommendations = _generate_recommendations(overall, clause_analysis, risk_analysis, contract_type)

    return {
        "success": True,
        "contract_type": contract_type,
        "word_count": len(text.split()),
        "overall_risk": overall,
        "risk_score": risk_score,
        "party_analysis": party_analysis,
        "clause_analysis": clause_analysis,
        "obligation_analysis": obligation_analysis,
        "risk_analysis": risk_analysis,
        "term_analysis": term_analysis,
        "issues": all_issues[:12],
        "total_issues": len(all_issues),
        "recommendations": recommendations[:8],
        "analysis_time": f"{time.time() - start_time:.1f}s"
    }


def _analyze_parties(text: str) -> dict:
    """Extract and analyze party information."""
    parties = []
    text_lines = text.split('\n')

    # Look for common party indicators
    party_indicators = [
        r"this\s+agreement\s+is\s+(made\s+)?(by\s+and\s+)?between",
        r"party\s+a", r"party\s+b",
        r"hereinafter\s+(referred\s+to\s+as|called)",
        r"the\s+company", r"the\s+client", r"the\s+vendor",
        r"the\s+service\s+provider", r"the\s+customer"
    ]

    for indicator in party_indicators:
        match = re.search(indicator, text, re.IGNORECASE)
        if match:
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 200)
            snippet = text[start:end].strip()
            parties.append(snippet[:150])
            break

    return {
        "parties_identified": len(parties),
        "party_count": len(re.findall(r'\bparty\b', text[:1000], re.IGNORECASE)),
        "details": parties[:2]
    }


def _analyze_clauses(text: str, text_lower: str, contract_type: str) -> dict:
    """Analyze specific legal clauses."""
    clauses = []
    issues = []
    score = 0

    clause_patterns = {
        "Indemnification": [
            r"indemnif", r"hold\s+harmless",
            r"defend\s+(against|from)"],
        "Limitation of Liability": [
            r"limitation\s+of\s+liability",
            r"liability\s+shall\s+(not\s+)?exceed",
            r"cap\s+on\s+liability"],
        "Confidentiality": [
            r"confidential", r"non[- ]?disclosure",
            r"proprietary\s+information"],
        "Termination": [
            r"termination", r"terminate",
            r"right\s+to\s+terminate"],
        "Governing Law": [
            r"governing\s+law", r"choice\s+of\s+law",
            r"jurisdiction"],
        "Dispute Resolution": [
            r"dispute\s+resolution", r"arbitration",
            r"mediation", r"litigation"],
        "Force Majeure": [
            r"force\s+majeure",
            r"act\s+of\s+god",
            r"beyond\s+(the\s+)?(reasonable\s+)?control"],
        "Non-Compete": [
            r"non[- ]?compete",
            r"non[- ]?solicit",
            r"restrictive\s+covenant"],
        "Intellectual Property": [
            r"intellectual\s+property",
            r"work[\s-]?made[\s-]?for[\s-]?hire",
            r"assignment\s+of"],
        "Warranty": [
            r"warrant(y|ies)",
            r"as\s+is", r"as-is"],
        "Payment Terms": [
            r"payment\s+terms", r"net\s+\d+",
            r"invoice", r"late\s+payment",
            r"interest\s+on\s+overdue"],
        "Data Protection": [
            r"data\s+protection", r"gdpr",
            r"ccpa", r"personal\s+data",
            r"data\s+breach", r"privacy"],
    }

    found_clauses = []
    for clause_name, patterns in clause_patterns.items():
        matched = False
        for p in patterns:
            if re.search(p, text_lower):
                if not matched:
                    found_clauses.append(clause_name)
                    matched = True
                    break

    clauses = [{"name": c, "found": True, "risk": "Medium"} for c in found_clauses]

    # Check for missing important clauses
    important = ["Indemnification", "Limitation of Liability", "Confidentiality",
                  "Termination", "Governing Law", "Dispute Resolution",
                  "Intellectual Property", "Warranty"]
    for imp in important:
        if imp not in found_clauses:
            clauses.append({"name": imp, "found": False,
                           "risk": "High" if imp in ["Indemnification", "Intellectual Property"] else "Medium"})
            issues.append({"severity": "warning", "field": imp,
                           "message": f"Missing '{imp}' clause"})
            score += 10

    return {
        "clauses_found": len([c for c in clauses if c["found"]]),
        "total_clauses_checked": len(important) + 4,
        "clauses": clauses,
        "issues": issues,
        "risk_score": min(100, score * 5)
    }


def _analyze_obligations(text: str, text_lower: str) -> dict:
    """Analyze obligations for each party."""
    clauses = []
    issues = []

    # Find shall/must/will obligations
    shall_count = len(re.findall(r'\bshall\b', text_lower))
    must_count = len(re.findall(r'\bmust\b', text_lower))
    will_count = len(re.findall(r'\bwill\b', text_lower))
    warrant_count = len(re.findall(r'\bwarrants?\b', text_lower))
    represent_count = len(re.findall(r'\brepresents?\b', text_lower))
    agree_count = len(re.findall(r'\bagrees?\s+to\b', text_lower))

    total_obligations = shall_count + must_count + will_count

    clauses.append({"name": f"Obligations ({total_obligations} total)",
                    "detail": f"{shall_count} 'shall', {must_count} 'must', {will_count} 'will'",
                    "risk": "Low" if total_obligations < 10 else "Medium"})

    # One-sided obligations check
    if shall_count > 20:
        issues.append({"severity": "warning", "field": "Obligations",
                        "message": f"High number of obligations ({shall_count} 'shall' clauses)"})
    if warrant_count > 3:
        issues.append({"severity": "info", "field": "Representations",
                        "message": f"Multiple representations/warranties ({warrant_count})"})

    return {
        "obligation_count": total_obligations,
        "shall_count": shall_count,
        "warrant_count": warrant_count,
        "clauses": clauses,
        "issues": issues
    }


def _analyze_risks(text: str, text_lower: str) -> dict:
    """Identify high-risk language and clauses."""
    issues = []
    risk_score = 0

    risk_patterns = {
        "critical": {
            "Non-solicitation": [r"non[- ]?solicit", r"no[- ]?hire"],
            "Automatic Renewal": [r"automatic(ally)?\s+renew", r"evergreen"],
            "Exclusive Dealing": [r"exclusiv(ity|e)", r"sole\s+supplier"],
            "Assignment Restriction": [r"shall\s+not\s+assign", r"cannot\s+be\s+assigned"],
            "Unlimited Liability": [r"unlimited\s+liability", r"no\s+(cap|limit).*liability"],
        },
        "high": {
            "Broad Indemnity": [r"indemnif.*(all|any|every)", r"broad\s+indemnif"],
            "Right to Audit": [r"right\s+to\s+audit", r"inspect.*records"],
            "Non-Refundable": [r"non[- ]?refundable", r"no\s+refund"],
            "Short Notice Period": [r"\d+\s*(day|business\s+day).*notice", r"notice.*\d+\s*(day)"],
            "Right of First Refusal": [r"right\s+of\s+first\s+refusal", r"rofr"],
        },
        "medium": {
            "Liquidated Damages": [r"liquidated\s+damages", r"penalty"],
            "Most Favored Nation": [r"most\s+favored", r"mfn"],
            "Minimum Commitment": [r"minimum\s+(commitment|purchase|volume|spend)"],
            "Price Escalation": [r"price\s+(escalat|increas)", r"rate\s+adjust"],
            "Subcontracting Ban": [r"shall\s+not\s+subcontract", r"no\s+subcontract"],
        }
    }

    found_risks = []
    for severity, patterns in risk_patterns.items():
        for risk_name, regex_list in patterns.items():
            for regex in regex_list:
                if re.search(regex, text_lower):
                    if risk_name not in [r["name"] for r in found_risks]:
                        risk_score_val = {"critical": 25, "high": 15, "medium": 8}[severity]
                        found_risks.append({"name": risk_name, "severity": severity, "risk_score": risk_score_val})
                        risk_score += risk_score_val
                        issues.append({"severity": severity, "field": risk_name,
                                       "message": f"High-risk clause detected: {risk_name}"})
                    break

    return {
        "risk_factors": found_risks,
        "risk_score": min(100, risk_score),
        "critical_count": len([r for r in found_risks if r["severity"] == "critical"]),
        "high_count": len([r for r in found_risks if r["severity"] == "high"]),
        "issues": issues
    }


def _analyze_terms(text: str, text_lower: str) -> dict:
    """Analyze contract term conditions."""
    issues = []
    score = 50

    # Duration
    duration_match = re.search(r'(\d+)\s*(month|year|day)s?\s*(term|period|duration)', text_lower)
    duration = duration_match.group(0).strip() if duration_match else None

    # Notice period
    notice_match = re.search(r'(\d+)\s*(day|month|year)s?\s*(notice|prior\s+notice)', text_lower)
    notice = notice_match.group(0).strip() if notice_match else None

    # Payment terms
    payment_match = re.search(r'net\s+(\d+)', text_lower)
    net_days = int(payment_match.group(1)) if payment_match else None

    if net_days and net_days >= 60:
        issues.append({"severity": "warning", "field": "Payment Terms",
                        "message": f"Net-{net_days} payment terms (long)"})
        score -= 15
    elif net_days and net_days < 15:
        issues.append({"severity": "info", "field": "Payment Terms",
                        "message": f"Net-{net_days} (favorable short terms)"})
        score += 10

    return {
        "score": min(100, max(10, score)),
        "duration": duration or "Not specified",
        "notice_period": notice or "Not specified",
        "auto_renewal": bool(re.search(r'automatic(ally)?\s+renew', text_lower)),
        "issues": issues
    }


def _overall_risk(risk_score: int, clause_analysis: dict, term_analysis: dict) -> dict:
    """Calculate overall risk rating."""
    combined = risk_score * 0.6 + clause_analysis.get("risk_score", 50) * 0.4
    combined = min(100, max(5, combined))

    if combined >= 70: rating, label, color = "High", "High Risk", "#ef4444"
    elif combined >= 45: rating, label, color = "Medium", "Moderate Risk", "#fbbf24"
    else: rating, label, color = "Low", "Low Risk", "#4ade80"

    return {
        "score": round(combined),
        "rating": rating,
        "label": label,
        "color": color
    }


def _generate_recommendations(overall: dict, clause_analysis: dict, risk_analysis: dict, contract_type: str) -> list:
    """Generate actionable contract recommendations."""
    recs = []

    if overall["rating"] == "High":
        recs.append("⚠️ This contract has significant risk — consider legal review before signing")

    missing_clauses = [c["name"] for c in clause_analysis.get("clauses", []) if not c["found"]]
    if missing_clauses:
        recs.append(f"Add missing clauses: {', '.join(missing_clauses[:4])}")

    for risk in risk_analysis.get("risk_factors", [])[:3]:
        if risk["severity"] == "critical":
            recs.append(f"🚨 Address critical risk: {risk['name']}")

    recs.append("Review termination conditions and notice periods carefully")
    recs.append("Ensure liability caps and indemnification terms are balanced")

    if not recs:
        recs.append("Contract appears reasonable — verify with standard legal review")

    return recs
