"""
Resume ATS Scanner
Rule-based resume analysis engine for ATS compatibility scoring.
No external NLP required — uses keyword matching and structure analysis.
"""

import time
import re


def analyze_resume(data: dict) -> dict:
    """Main resume analysis function."""
    start_time = time.time()

    resume_text = data.get("resume_text", "")
    job_description = data.get("job_description", "")
    role_title = data.get("role_title", "")
    years_experience = data.get("years_experience", "")

    if not resume_text:
        return {"success": False, "error": "Resume text is required"}

    resume_lower = resume_text.lower()
    jd_lower = job_description.lower() if job_description else ""

    # Core analysis
    keyword_analysis = _analyze_keywords(resume_lower, jd_lower, job_description)
    section_analysis = _analyze_sections(resume_text)
    experience_analysis = _analyze_experience(resume_text, years_experience)
    formatting_analysis = _analyze_formatting(resume_text)
    education_analysis = _analyze_education(resume_text)

    # Overall score (weighted)
    weights = {
        "keyword_match": 0.35,
        "section_completeness": 0.20,
        "experience": 0.25,
        "formatting": 0.10,
        "education": 0.10
    }
    overall = round(
        keyword_analysis["score"] * weights["keyword_match"] +
        section_analysis["score"] * weights["section_completeness"] +
        experience_analysis["score"] * weights["experience"] +
        formatting_analysis["score"] * weights["formatting"] +
        education_analysis["score"] * weights["education"]
    )

    all_issues = []
    for a in [keyword_analysis, section_analysis, experience_analysis, formatting_analysis, education_analysis]:
        all_issues.extend(a.get("issues", []))

    all_recommendations = []
    for a in [keyword_analysis, section_analysis, experience_analysis, formatting_analysis, education_analysis]:
        all_recommendations.extend(a.get("recommendations", []))

    result = {
        "success": True,
        "overall_score": overall,
        "ats_grade": _grade(overall),
        "keyword_analysis": keyword_analysis,
        "section_analysis": section_analysis,
        "experience_analysis": experience_analysis,
        "formatting_analysis": formatting_analysis,
        "education_analysis": education_analysis,
        "total_issues": len(all_issues),
        "issues": all_issues[:10],
        "recommendations": all_recommendations[:8],
        "analysis_time": f"{time.time() - start_time:.1f}s"
    }

    if job_description:
        result["job_title_match"] = _title_match(resume_text, role_title)
        result["ats_score"] = overall

    return result


def _analyze_keywords(resume_lower: str, jd_lower: str, jd_raw: str) -> dict:
    """Analyze keyword match between resume and job description."""
    issues = []
    recs = []
    score = 50

    if not jd_raw:
        return {
            "score": 50,
            "matched_keywords": [],
            "missing_keywords": [],
            "keyword_coverage": 0,
            "issues": [{"severity": "info", "message": "No job description provided for keyword comparison"}],
            "recommendations": ["Add a job description to enable keyword matching"]
        }

    # Extract keywords from job description
    tech_keywords = _extract_tech_keywords(jd_raw)
    soft_keywords = _extract_soft_keywords(jd_raw)

    matched_tech = [k for k in tech_keywords if k.lower() in resume_lower]
    matched_soft = [k for k in soft_keywords if k.lower() in resume_lower]
    missing_tech = [k for k in tech_keywords if k.lower() not in resume_lower]
    missing_soft = [k for k in soft_keywords if k.lower() not in resume_lower]

    total_keywords = len(tech_keywords) + len(soft_keywords)
    matched_count = len(matched_tech) + len(matched_soft)

    if total_keywords > 0:
        coverage = (matched_count / total_keywords) * 100
        score = min(100, int(coverage * 1.2))  # Scale slightly
    else:
        coverage = 0

    if missing_tech:
        issues.append({"severity": "warning" if len(missing_tech) > 3 else "info",
                        "field": "Keywords",
                        "message": f"Missing {len(missing_tech)} technical keywords from job description"})
        recs.append(f"Add these keywords from the job description: {', '.join(missing_tech[:5])}")

    if len(tech_keywords) == 0:
        issues.append({"severity": "info", "field": "Keywords", "message": "No technical keywords detected in job description"})

    return {
        "score": max(15, score),
        "matched_technical": matched_tech[:10],
        "matched_soft": matched_soft[:10],
        "missing_technical": missing_tech[:10],
        "missing_soft": missing_soft[:5],
        "keyword_coverage": round(coverage, 1),
        "total_keywords_in_jd": total_keywords,
        "issues": issues[:3],
        "recommendations": recs[:3]
    }


def _analyze_sections(text: str) -> dict:
    """Analyze resume section completeness."""
    issues = []
    score = 100
    text_lower = text.lower()

    required = {
        "experience": ["experience", "work history", "employment", "work experience"],
        "education": ["education", "academic", "degree", "university"],
        "skills": ["skills", "technical skills", "core competencies"]
    }

    preferred = {
        "summary": ["summary", "profile", "objective", "about"],
        "projects": ["projects", "portfolio"],
        "certifications": ["certification", "certificate"],
        "languages": ["languages"],
        "publications": ["publication"]
    }

    found_sections = {}
    for section, keywords in required.items():
        found = any(k in text_lower for k in keywords)
        found_sections[section] = found
        if not found:
            issues.append({"severity": "warning", "field": "Sections", "message": f"Missing '{section}' section"})
            score -= 20

    for section, keywords in preferred.items():
        found = any(k in text_lower for k in keywords)
        found_sections[section] = found
        if not found:
            score -= 3

    return {
        "score": max(10, score),
        "sections_found": found_sections,
        "total_sections": sum(1 for v in found_sections.values() if v),
        "issues": issues,
        "recommendations": [f"Add a '{s}' section" for s, f in found_sections.items() if not f and s in required]
    }


def _analyze_experience(text: str, years_input: str) -> dict:
    """Analyze experience quality."""
    issues = []
    recs = []
    score = 60

    text_lower = text.lower()

    # Count action verbs
    action_verbs = ["achieved", "implemented", "developed", "managed", "led", "created",
                    "designed", "improved", "reduced", "increased", "launched", "optimized",
                    "built", "delivered", "drove", "established", "generated", "grew"]
    verb_count = sum(1 for v in action_verbs if v in text_lower)
    verb_score = min(25, verb_count * 3)

    # Quantifiable results
    has_numbers = bool(re.search(r'\d+%|\$\d+|\d+x|\d+%', text))
    if has_numbers:
        verb_score += 15

    # Years experience match
    if years_input:
        years_match = re.search(r'(\d+)\+?\s*years?', text_lower)
        if years_match:
            stated_years = int(years_match.group(1))
            try:
                input_years = int(re.sub(r'[^0-9]', '', years_input) or 0)
                if stated_years < input_years:
                    issues.append({"severity": "warning", "field": "Experience",
                                    "message": f"Resume shows {stated_years}yrs, expected {input_years}yrs"})
                    score -= 10
            except ValueError:
                pass

    if verb_count < 3:
        issues.append({"severity": "warning", "field": "Action Verbs",
                        "message": "Few action verbs used (achieved, implemented, etc.)"})
        recs.append("Use more action verbs to describe accomplishments")
    if not has_numbers:
        issues.append({"severity": "info", "field": "Quantification",
                        "message": "No quantified achievements found (%, $, etc.)"})
        recs.append("Add quantifiable achievements (%, $ amounts, time saved)")

    score = min(100, score + verb_score)

    return {
        "score": score,
        "action_verbs_found": verb_count,
        "has_quantified_results": has_numbers,
        "issues": issues,
        "recommendations": recs
    }


def _analyze_formatting(text: str) -> dict:
    """Analyze ATS-friendly formatting."""
    issues = []
    score = 100

    # Check for tables
    if re.search(r'\|.*\|.*\|', text):
        issues.append({"severity": "warning", "field": "Formatting",
                        "message": "Tables detected (may confuse ATS parsing)"})
        score -= 15

    # Check for columns
    lines = text.split('\n')
    for line in lines[:50]:
        if re.search(r'\t', line):
            issues.append({"severity": "info", "field": "Formatting",
                            "message": "Tabs detected (may cause formatting issues)"})
            score -= 5
            break

    # Check length
    word_count = len(text.split())
    if word_count < 200:
        issues.append({"severity": "warning", "field": "Length",
                        "message": f"Very short resume ({word_count} words)"})
        score -= 20
    elif word_count > 1500:
        issues.append({"severity": "info", "field": "Length",
                        "message": f"Long resume ({word_count} words, consider condensing)"})
        score -= 5

    # Check for email/phone
    if not re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', text):
        issues.append({"severity": "critical", "field": "Contact",
                        "message": "No email address found"})
        score -= 20
    if not re.search(r'\b\d{3}[-.)]\d{3}[-.]\d{4}\b', text):
        issues.append({"severity": "info", "field": "Contact",
                        "message": "No phone number found"})
        score -= 5

    return {
        "score": max(10, score),
        "word_count": word_count,
        "has_email": bool(re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', text)),
        "has_phone": bool(re.search(r'\b\d{3}[-.)]\d{3}[-.]\d{4}\b', text)),
        "issues": issues,
        "recommendations": []
    }


def _analyze_education(text: str) -> dict:
    """Analyze education section."""
    issues = []
    score = 60

    text_lower = text.lower()

    degree_levels = {
        "phd": 20, "doctorate": 20,
        "master": 15, "mba": 15,
        "bachelor": 10, "b.s.": 10, "b.a.": 10, "bs": 10, "ba": 10,
        "associate": 5
    }

    found_degrees = []
    max_points = 0
    for degree, points in degree_levels.items():
        if degree in text_lower:
            found_degrees.append(degree.upper())
            max_points = max(max_points, points)

    if not found_degrees:
        issues.append({"severity": "info", "field": "Education",
                        "message": "No formal education mentioned"})
        score = 30
    else:
        score = 50 + max_points * 2

    # Check for institution names
    institutions = ["university", "college", "institute", "school of"]
    has_institution = any(inst in text_lower for inst in institutions)
    if not has_institution and found_degrees:
        issues.append({"severity": "info", "field": "Education",
                        "message": "Degree listed but institution name unclear"})
        score -= 10

    return {
        "score": min(100, score),
        "highest_degree": found_degrees[-1] if found_degrees else "Not specified",
        "degrees_found": found_degrees[:3],
        "issues": issues,
        "recommendations": []
    }


def _title_match(text: str, role_title: str) -> dict:
    """Check if resume content matches the target role."""
    if not role_title:
        return {"match": False, "message": "No role title specified"}

    text_lower = text.lower()
    title_lower = role_title.lower()
    title_words = title_lower.split()

    matched = sum(1 for w in title_words if w in text_lower and len(w) > 2)
    total = len([w for w in title_words if len(w) > 2])

    return {
        "match": matched / max(total, 1) >= 0.5,
        "score": round((matched / max(total, 1)) * 100),
        "title_mentioned": role_title.lower() in text_lower
    }


def _extract_tech_keywords(text: str) -> list:
    """Extract technical keywords from text."""
    tech_terms = [
        "python", "javascript", "typescript", "java", "c++", "ruby", "go",
        "react", "angular", "vue", "node", "django", "flask", "spring",
        "sql", "nosql", "mongodb", "postgresql", "mysql", "redis",
        "aws", "azure", "gcp", "docker", "kubernetes", "terraform",
        "git", "ci/cd", "jenkins", "linux", "rest", "graphql", "api",
        "machine learning", "deep learning", "nlp", "data science",
        "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy",
        "html", "css", "sass", "webpack", "babel", "jest",
        "agile", "scrum", "jira", "product management",
        "tableau", "power bi", "excel", "looker", "airflow"
    ]
    text_lower = text.lower()
    return [t for t in tech_terms if t in text_lower]


def _extract_soft_keywords(text: str) -> list:
    """Extract soft skills from text."""
    soft_terms = [
        "leadership", "communication", "teamwork", "problem-solving",
        "analytical", "strategic", "creative", "detail-oriented",
        "mentoring", "presentation", "negotiation", "collaboration",
        "time management", "project management", "critical thinking"
    ]
    text_lower = text.lower()
    return [t for t in soft_terms if t in text_lower]


def _grade(score: int) -> dict:
    """Convert numerical score to letter grade."""
    if score >= 85: return {"letter": "A", "label": "Excellent Match", "color": "#4ade80"}
    if score >= 70: return {"letter": "B", "label": "Good Match", "color": "#60a5fa"}
    if score >= 55: return {"letter": "C", "label": "Average", "color": "#fbbf24"}
    if score >= 40: return {"letter": "D", "label": "Weak Match", "color": "#fb923c"}
    return {"letter": "F", "label": "Poor Match", "color": "#ef4444"}
