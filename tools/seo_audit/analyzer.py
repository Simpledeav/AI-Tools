"""
SEO Audit Analyzer
Rule-based on-page SEO analysis using urllib fetch + pattern matching.
No external APIs required.
"""

import urllib.request
import urllib.error
import ssl
import re
import time
import math


def analyze_seo(url: str) -> dict:
    """Main SEO analysis function."""
    start_time = time.time()

    html, headers, final_url, response_time = _fetch_url(url)

    result = {
        "success": True,
        "url": final_url or url,
        "domain": re.sub(r"^https?://(www\.)?", "", (final_url or url).rstrip("/")),
        "scan_time": f"{time.time() - start_time:.1f}s",
        "response_time_ms": response_time,
    }

    # Analyze categories
    result["meta_tags"] = _analyze_meta_tags(html)
    result["headings"] = _analyze_headings(html)
    result["images"] = _analyze_images(html)
    result["links"] = _analyze_links(html)
    result["performance"] = _analyze_performance(html, response_time)
    result["content"] = _analyze_content(html)
    result["mobile_friendly"] = _analyze_mobile(html)
    result["security"] = _analyze_security(html, headers)

    # Overall scoring
    scores = {
        "meta_tags": result["meta_tags"]["score"],
        "headings": result["headings"]["score"],
        "images": result["images"]["score"],
        "links": result["links"]["score"],
        "performance": result["performance"]["score"],
        "content": result["content"]["score"],
        "mobile": result["mobile_friendly"]["score"],
        "security": result["security"]["score"],
    }

    result["scores"] = scores
    result["overall_score"] = round(sum(scores.values()) / len(scores))
    result["grade"] = _grade(result["overall_score"])

    # Collect issues
    all_issues = []
    for cat in ["meta_tags", "headings", "images", "links", "performance", "content", "mobile_friendly", "security"]:
        for issue in result[cat].get("issues", []):
            all_issues.append(issue)
    result["total_issues"] = len(all_issues)
    result["critical_issues"] = sum(1 for i in all_issues if i.get("severity") == "critical")

    # Recommendations
    result["recommendations"] = _generate_recommendations(all_issues, scores)

    return result


def _fetch_url(url: str) -> tuple:
    """Fetch website content."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                         "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
    )

    start = time.time()
    try:
        resp = urllib.request.urlopen(req, timeout=15, context=ctx)
        response_time = int((time.time() - start) * 1000)
        html = resp.read().decode("utf-8", errors="replace")[:150000]
        headers = dict(resp.headers)
        return html, headers, resp.geturl(), response_time
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.reason}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Connection failed: {e.reason}")
    except Exception as e:
        raise RuntimeError(f"Failed to fetch: {str(e)}")


def _analyze_meta_tags(html: str) -> dict:
    """Analyze meta tags including title, description, OG, Twitter, etc."""
    issues = []
    score = 100

    # Title
    title = _extract_tag(html, "title")
    title_len = len(title) if title else 0
    if not title:
        issues.append({"severity": "critical", "field": "Title Tag", "message": "Missing <title> tag"})
        score -= 30
    elif title_len < 30:
        issues.append({"severity": "warning", "field": "Title Tag", "message": f"Title too short ({title_len} chars, min 30)"})
        score -= 10
    elif title_len > 60:
        issues.append({"severity": "warning", "field": "Title Tag", "message": f"Title may be truncated in SERP ({title_len} chars)"})
        score -= 5

    # Meta description
    desc = _extract_meta(html, "description")
    desc_len = len(desc) if desc else 0
    if not desc:
        issues.append({"severity": "critical", "field": "Meta Description", "message": "Missing meta description"})
        score -= 25
    elif desc_len < 50:
        issues.append({"severity": "warning", "field": "Meta Description", "message": f"Description too short ({desc_len} chars)"})
        score -= 10
    elif desc_len > 160:
        issues.append({"severity": "info", "field": "Meta Description", "message": f"Description may be truncated ({desc_len} chars)"})
        score -= 5

    # Viewport
    if not _extract_meta(html, "viewport"):
        issues.append({"severity": "critical", "field": "Viewport", "message": "Missing viewport meta tag"})
        score -= 20

    # Open Graph
    og_tags = re.findall(r'<meta[^>]*property=["\']og:([^"\']+)["\'][^>]*content=["\']([^"\']*)["\']', html, re.IGNORECASE)
    og_present = {t[0]: t[1] for t in og_tags}
    if "title" not in og_present:
        issues.append({"severity": "warning", "field": "Open Graph", "message": "Missing og:title"})
        score -= 5
    if "description" not in og_present:
        issues.append({"severity": "info", "field": "Open Graph", "message": "Missing og:description"})
        score -= 3
    if "image" not in og_present:
        issues.append({"severity": "info", "field": "Open Graph", "message": "Missing og:image"})
        score -= 2

    # Canonical
    if not re.search(r'<link[^>]*rel=["\']canonical["\']', html, re.IGNORECASE):
        issues.append({"severity": "info", "field": "Canonical", "message": "Missing canonical tag"})
        score -= 5

    return {
        "score": max(0, score),
        "title": title or "",
        "title_length": title_len,
        "description": (desc or "")[:200],
        "description_length": desc_len,
        "has_viewport": bool(_extract_meta(html, "viewport")),
        "has_canonical": bool(re.search(r'<link[^>]*rel=["\']canonical["\']', html, re.IGNORECASE)),
        "og_tags": len(og_tags),
        "issues": issues
    }



def _analyze_images(html: str) -> dict:
    """Analyze image tags for alt text and attributes."""
    issues = []
    score = 100

    img_pattern = re.compile(r'<img[^>]*>', re.IGNORECASE)
    images = img_pattern.findall(html)

    total = len(images)
    missing_alt = 0
    missing_src = 0
    has_alt_text = 0

    for img in images:
        if not re.search(r'alt\s*=\s*["\']([^"\']*)["\']', img, re.IGNORECASE):
            missing_alt += 1
        else:
            alt_match = re.search(r'alt\s*=\s*["\']([^"\']*)["\']', img, re.IGNORECASE)
            if alt_match and alt_match.group(1).strip():
                has_alt_text += 1
        if not re.search(r'src\s*=\s*["\']', img, re.IGNORECASE):
            missing_src += 1

    if total > 0:
        alt_pct = (missing_alt / total) * 100
        if alt_pct > 50:
            issues.append({"severity": "warning", "field": "Alt Text", "message": f"{missing_alt}/{total} images missing alt text ({alt_pct:.0f}%)"})
            score -= 15
        elif alt_pct > 0:
            issues.append({"severity": "info", "field": "Alt Text", "message": f"{missing_alt}/{total} images missing alt text"})
            score -= 5

    if missing_src > 0:
        issues.append({"severity": "critical", "field": "Images", "message": f"{missing_src} images missing src attribute"})
        score -= 10

    return {
        "score": max(0, score),
        "total_images": total,
        "with_alt": has_alt_text,
        "missing_alt": missing_alt,
        "issues": issues
    }


def _analyze_links(html: str) -> dict:
    """Analyze internal and external links."""
    issues = []
    score = 100

    all_links = re.findall(r'<a[^>]*href=["\']([^"\']*)["\']', html, re.IGNORECASE)
    internal = [l for l in all_links if l.startswith(("/", "#")) or not l.startswith("http")]
    external = [l for l in all_links if l.startswith("http") and "#" not in l]
    broken_pattern = re.findall(r'<a[^>]*href=["\']([^"\']*error[^"\']*)["\']', html, re.IGNORECASE)

    if len(all_links) == 0:
        issues.append({"severity": "warning", "field": "Links", "message": "No internal links found"})
        score -= 15

    if len(external) > 50:
        issues.append({"severity": "info", "field": "External Links", "message": f"High number of external links ({len(external)})"})
        score -= 3

    return {
        "score": max(0, score),
        "total_links": len(all_links),
        "internal": len(internal),
        "external": len(external),
        "issues": issues
    }


def _analyze_performance(html: str, response_time: int) -> dict:
    """Analyze page performance signals."""
    issues = []
    score = 100

    if response_time > 3000:
        issues.append({"severity": "critical", "field": "Response Time", "message": f"Slow response ({response_time}ms)"})
        score -= 25
    elif response_time > 1000:
        issues.append({"severity": "warning", "field": "Response Time", "message": f"Moderate response time ({response_time}ms)"})
        score -= 10

    # Check for render-blocking resources
    css_count = len(re.findall(r'<link[^>]*href=["\'][^"\']*\.css', html, re.IGNORECASE))
    js_count = len(re.findall(r'<script[^>]*src=["\']', html, re.IGNORECASE))

    if css_count > 3:
        issues.append({"severity": "info", "field": "CSS Files", "message": f"{css_count} CSS files (consider bundling)"})
        score -= 3
    if js_count > 10:
        issues.append({"severity": "info", "field": "JS Files", "message": f"{js_count} JS files (consider bundling)"})
        score -= 3

    html_size_kb = len(html.encode("utf-8")) / 1024
    if html_size_kb > 200:
        issues.append({"severity": "warning", "field": "HTML Size", "message": f"Large HTML ({html_size_kb:.0f}KB)"})
        score -= 10

    return {
        "score": max(0, score),
        "response_time_ms": response_time,
        "html_size_kb": round(html_size_kb, 1),
        "css_files": css_count,
        "js_files": js_count,
        "issues": issues
    }


def _analyze_content(html: str) -> dict:
    """Analyze content quality signals."""
    issues = []
    score = 100

    text = re.sub(r'<[^>]+>', ' ', html)
    text = re.sub(r'\s+', ' ', text).strip()
    word_count = len(text.split())

    if word_count < 300:
        issues.append({"severity": "warning", "field": "Content", "message": f"Thin content ({word_count} words, min 300 recommended)"})
        score -= 20
    elif word_count < 600:
        issues.append({"severity": "info", "field": "Content", "message": f"Moderate content ({word_count} words, 600+ recommended)"})
        score -= 5

    return {
        "score": max(0, score),
        "word_count": word_count,
        "issues": issues
    }


def _analyze_mobile(html: str) -> dict:
    """Analyze mobile-friendliness signals."""
    issues = []
    score = 100

    has_viewport = bool(_extract_meta(html, "viewport"))
    if not has_viewport:
        issues.append({"severity": "critical", "field": "Mobile", "message": "No viewport meta tag"})
        score -= 30

    has_media_queries = bool(re.search(r'@media\s*\(', html, re.IGNORECASE))
    if not has_media_queries:
        issues.append({"severity": "warning", "field": "Mobile", "message": "No CSS media queries detected"})
        score -= 15

    return {
        "score": max(0, score),
        "viewport_configured": has_viewport,
        "responsive_css": has_media_queries,
        "issues": issues
    }


def _analyze_security(html: str, headers: dict) -> dict:
    """Analyze security headers and signals."""
    issues = []
    score = 100

    # SSL check from URL
    if not headers.get("Strict-Transport-Security"):
        issues.append({"severity": "warning", "field": "Security", "message": "Missing HSTS header"})
        score -= 10

    if not headers.get("X-Frame-Options"):
        issues.append({"severity": "warning", "field": "Security", "message": "Missing X-Frame-Options (clickjacking risk)"})
        score -= 10

    if not headers.get("X-Content-Type-Options"):
        issues.append({"severity": "info", "field": "Security", "message": "Missing X-Content-Type-Options header"})
        score -= 5

    if not headers.get("Content-Security-Policy"):
        issues.append({"severity": "info", "field": "Security", "message": "Missing Content-Security-Policy header"})
        score -= 5

    server = headers.get("Server", "")
    return {
        "score": max(0, score),
        "server": server,
        "hsts": "Strict-Transport-Security" in headers,
        "x_frame_options": headers.get("X-Frame-Options", ""),
        "content_security_policy": "Content-Security-Policy" in headers,
        "issues": issues
    }


def _generate_recommendations(issues: list, scores: dict) -> list:
    """Generate prioritized recommendations."""
    critical = [i for i in issues if i.get("severity") == "critical"]
    warnings = [i for i in issues if i.get("severity") == "warning"]
    infos = [i for i in issues if i.get("severity") == "info"]

    recs = []
    for issue in critical:
        recs.append(f"🔴 {issue['field']}: {issue['message']}")
    for issue in warnings[:5]:
        recs.append(f"🟡 {issue['field']}: {issue['message']}")
    for issue in infos[:3]:
        recs.append(f"🔵 {issue['field']}: {issue['message']}")

    if not recs:
        recs.append("✅ No major SEO issues detected — your on-page SEO looks good!")

    return recs


def _grade(score: int) -> dict:
    """Convert numerical score to letter grade."""
    if score >= 90: return {"letter": "A", "label": "Excellent", "color": "#4ade80"}
    if score >= 80: return {"letter": "B", "label": "Good", "color": "#60a5fa"}
    if score >= 60: return {"letter": "C", "label": "Fair", "color": "#fbbf24"}
    if score >= 40: return {"letter": "D", "label": "Poor", "color": "#fb923c"}
    return {"letter": "F", "label": "Critical", "color": "#ef4444"}


def _extract_tag(html: str, tag: str) -> str:
    """Extract content from an HTML tag."""
    m = re.search(f'<{tag}[^>]*>(.*?)</{tag}>', html, re.IGNORECASE | re.DOTALL)
    if m:
        return re.sub(r'<[^>]+>', '', m.group(1)).strip()
    return ""


def _extract_meta(html: str, name: str) -> str:
    """Extract meta tag content by name or property."""
    patterns = [
        rf'<meta[^>]*name=["\']{name}["\'][^>]*content=["\']([^"\']*)["\']',
        rf'<meta[^>]*property=["\'](?:og|twitter):{name}["\'][^>]*content=["\']([^"\']*)["\']',
        rf'<meta[^>]*content=["\']([^"\']*)["\'][^>]*name=["\']{name}["\']',
    ]
    for p in patterns:
        m = re.search(p, html, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return ""


def _analyze_headings(html: str) -> dict:
    """Analyze heading structure (H1-H6)."""
    issues = []
    score = 100

    headings = {}
    for level in range(1, 7):
        pattern = rf'<h{level}[^>]*>(.*?)</h{level}>'
        matches = re.findall(pattern, html, re.IGNORECASE | re.DOTALL)
        headings[f"h{level}"] = [re.sub(r'<[^>]+>', '', m).strip() for m in matches if re.sub(r'<[^>]+>', '', m).strip()]

    h1_count = len(headings.get("h1", []))
    if h1_count == 0:
        issues.append({"severity": "critical", "field": "H1", "message": "Missing H1 heading"})
        score -= 25
    elif h1_count > 1:
        issues.append({"severity": "warning", "field": "H1", "message": f"Multiple H1 tags ({h1_count})"})
        score -= 10

    total = sum(len(v) for v in headings.values())

    return {
        "score": max(0, score),
        "total_headings": total,
        "h1_count": h1_count,
        "h1_text": headings.get("h1", [])[:3],
        "structure": {k: len(v) for k, v in headings.items()},
        "issues": issues
    }
