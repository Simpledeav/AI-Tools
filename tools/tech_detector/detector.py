"""
Website Technology Detector
Fetches website HTML using urllib, detects technologies via pattern matching.
No external APIs or libraries needed beyond Python standard lib + Flask.
"""

import urllib.request
import urllib.error
import ssl
import re
import time
import json


# ─── Technology Fingerprint Database ─────────────────────────────────────

FINGERPRINTS = {
    "cms": {
        "WordPress": [r"wp-content", r"wp-includes", r"WordPress"],
        "Joomla": [r"/media/jui/", r"Joomla!"],
        "Drupal": [r"Drupal\.settings", r"/sites/default/"],
        "Shopify": [r"cdn\.shopify\.com", r"Shopify\.shop"],
        "Wix": [r"wixstatic\.com", r"X-Wix-"],
        "Squarespace": [r"squarespace\.com", r"static\.squarespace"],
        "Webflow": [r"webflow\.com", r"Webflow"],
        "Ghost": [r"ghost\.io", r"/ghost/"],
        "Magento": [r"Mage\.Cookies", r"/skin/frontend/"],
        "PrestaShop": [r"prestashop"],
    },
    "javascript_frameworks": {
        "React": [r"react(\.development|\.production)?\.js", r"__REACT_DEVTOOLS", r"data-reactroot", r"react-dom"],
        "Vue.js": [r"vue(\.min)?\.js", r"__vue__", r"data-v-"],
        "Angular": [r"ng-version=", r"angular\.js", r"_nghost", r"angular\/core"],
        "Next.js": [r"__NEXT_DATA__", r"_next/static"],
        "Nuxt.js": [r"__nuxt", r"nuxt\.js"],
        "Svelte": [r"__svelte", r"svelte"],
        "jQuery": [r"jquery[.-]", r"\$\.fn\.jquery"],
        "Alpine.js": [r"alpinejs", r"x-data"],
        "HTMX": [r"htmx", r"hx-get", r"hx-post"],
        "GSAP": [r"gsap", r"TweenMax"],
    },
    "css_frameworks": {
        "Bootstrap": [r"bootstrap(\.min)?\.css", r"bootstrap\.js"],
        "Tailwind CSS": [r"tailwind", r"tailwindcss"],
        "Bulma": [r"bulma\.css", r"bulma(\.min)?"],
        "Foundation": [r"foundation\.css"],
        "Materialize": [r"materialize\.css"],
        "Material UI": [r"@mui", r"material-ui"],
        "DaisyUI": [r"daisyui"],
    },
    "analytics": {
        "Google Analytics 4": [r"gtag\(", r"G-[A-Z0-9]+"],
        "Google Analytics": [r"google-analytics\.com", r"UA-\d+-\d+"],
        "Google Tag Manager": [r"googletagmanager\.com", r"GTM-"],
        "Facebook Pixel": [r"fbq\(", r"connect\.facebook\.net/.*fbevents"],
        "Hotjar": [r"hotjar\.com", r"hj\("],
        "Mixpanel": [r"mixpanel\.com"],
        "Segment": [r"segment\.com", r"analytics\.js"],
        "Heap": [r"heap\.js", r"heapanalytics\.com"],
        "Amplitude": [r"amplitude\.com", r"amplitude\.js"],
        "Clarity": [r"clarity\.ms", r"clarity"],
    },
    "hosting": {
        "Cloudflare": [None],  # Detected from headers
        "AWS": [r"x-amz-", r"amazonaws\.com"],
        "Vercel": [None],  # Headers
        "Netlify": [None],  # Headers
        "GitHub Pages": [r"github\.io"],
        "Heroku": [None],  # Headers
        "Nginx": [None],  # Headers
        "Apache": [None],  # Headers
    },
    "ecommerce": {
        "WooCommerce": [r"woocommerce", r"wc-"],
        "Magento": [r"Mage\.Cookies", r"/skin/frontend/"],
        "Shopify": [r"Shopify\.shop", r"myshopify\.com"],
        "BigCommerce": [r"bigcommerce\.com"],
        "Snipcart": [r"snipcart"],
        "Stripe Payment": [r"js\.stripe\.com", r"stripe\.js"],
    },
    "marketing_crm": {
        "HubSpot": [r"hs-scripts\.com", r"hubspot\.com"],
        "Intercom": [r"intercom\.io", r"intercomcdn\.com"],
        "Zendesk": [r"zdassets\.com", r"zendesk\.com"],
        "Mailchimp": [r"mailchimp\.com", r"chimpstatic\.com"],
        "Drift": [r"drift\.com", r"drift\.js"],
        "Crisp": [r"crisp\.chat"],
        "Salesforce": [r"salesforce\.com", r"force\.com"],
    },
    "security": {
        "reCAPTCHA v3": [r"recaptcha/api\.js", r"recaptcha\.com"],
        "reCAPTCHA v2": [r"recaptcha/api\.js"],
        "hCaptcha": [r"hcaptcha\.com"],
        "Cloudflare Turnstile": [r"challenges\.cloudflare\.com"],
    },
    "server": {
        "PHP": [None],  # Headers
        "ASP.NET": [None],  # Headers
        "Node.js/Express": [None],  # Headers
        "Python": [None],  # Headers
        "Ruby": [None],  # Headers
        "Java": [None],  # Headers
    },
    "cdn": {
        "Cloudflare CDN": [r"cdnjs\.cloudflare\.com"],
        "jsDelivr": [r"cdn\.jsdelivr\.net"],
        "unpkg": [r"unpkg\.com"],
        "Amazon CloudFront": [r"cloudfront\.net"],
        "Fastly": [None],  # Headers
        "Akamai": [None],  # Headers
        "Google CDN": [r"ajax\.googleapis\.com", r"fonts\.googleapis\.com"],
    }
}

# Header-based detection (checked separately)
HEADER_FINGERPRINTS = {
    "server": {
        "Nginx": ["nginx"],
        "Apache": ["Apache"],
        "Cloudflare": ["cloudflare"],
        "Vercel": ["vercel"],
        "Netlify": ["Netlify"],
        "Heroku": ["Heroku"],
        "Fastly": ["Fastly"],
        "PHP": ["PHP"],
        "ASP.NET": ["ASP\.NET", "X-AspNet"],
        "Node.js/Express": ["Express"],
        "Python": ["Python"],
    },
    "hosting": {
        "Cloudflare": ["cf-ray"],
        "Vercel": ["x-vercel"],
        "Netlify": ["x-netlify"],
        "Heroku": ["x-heroku"],
        "Fastly": ["x-served-by"],
    }
}


def detect_from_html(html: str, headers: dict) -> dict:
    """Detect technologies from HTML content and response headers."""
    detected = {}
    html_lower = html.lower()

    # HTML-based detection
    for category, techs in FINGERPRINTS.items():
        cat_results = []
        for tech_name, patterns in techs.items():
            confidence = "Low"
            for pattern in patterns:
                if pattern is None:
                    continue  # Header-only detection
                try:
                    if re.search(pattern, html, re.IGNORECASE):
                        confidence = "Medium" if confidence == "Low" else "High"
                except re.error:
                    pass
            if confidence != "Low":
                cat_results.append({"name": tech_name, "confidence": confidence})
        if cat_results:
            detected[category] = cat_results

    # Header-based detection
    for category, techs in HEADER_FINGERPRINTS.items():
        if category not in detected:
            detected[category] = []
        for tech_name, patterns in techs.items():
            for header_name, header_value in headers.items():
                header_combined = f"{header_name}: {header_value}".lower()
                for pattern in patterns:
                    if re.search(pattern, header_combined, re.IGNORECASE):
                        # Check if already detected
                        if not any(t["name"] == tech_name for t in detected.get(category, [])):
                            cat = detected.setdefault(category, [])
                            cat.append({"name": tech_name, "confidence": "High"})

    return detected


def fetch_website(url: str) -> tuple:
    """
    Fetch website HTML and headers using urllib.
    Returns (html, headers_dict, final_url, response_time_ms) or raises.
    """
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
            "Accept-Language": "en-US,en;q=0.5",
        }
    )

    start = time.time()
    try:
        resp = urllib.request.urlopen(req, timeout=15, context=ctx)
        response_time = int((time.time() - start) * 1000)
        final_url = resp.geturl()
        html = resp.read().decode("utf-8", errors="replace")[:100000]  # First 100KB
        headers = dict(resp.headers)
        return html, headers, final_url, response_time
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.reason}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Connection failed: {e.reason}")
    except Exception as e:
        raise RuntimeError(f"Failed to fetch: {str(e)}")


def extract_page_meta(html: str) -> dict:
    """Extract basic page metadata from HTML."""
    meta = {}
    title_match = re.search(r'<title[^>]*>(.*?)</title>', html, re.IGNORECASE | re.DOTALL)
    meta["title"] = title_match.group(1).strip() if title_match else ""

    gen_match = re.search(r'<meta[^>]*name=["\']generator["\'][^>]*content=["\']([^"\']*)["\']',
                          html, re.IGNORECASE)
    meta["generator"] = gen_match.group(1).strip() if gen_match else ""

    desc_match = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']*)["\']',
                           html, re.IGNORECASE)
    meta["description"] = desc_match.group(1).strip() if desc_match else ""

    return meta


def generate_summary(detected: dict, total: int) -> str:
    """Generate a one-paragraph tech stack summary."""
    all_techs = []
    for cat, techs in detected.items():
        for t in techs:
            all_techs.append(t["name"])

    if not all_techs:
        return "No specific technologies were detected on this website."

    categories_found = [cat.replace("_", " ") for cat in detected.keys()]
    return f"This site uses {total} detectable technologies including {', '.join(all_techs[:5])}. " \
           f"Technologies span {', '.join(categories_found[:4])} categories."


def estimate_sophistication(total: int) -> str:
    """Estimate site sophistication based on tech count."""
    if total >= 20:
        return "Enterprise"
    elif total >= 12:
        return "Advanced"
    elif total >= 6:
        return "Intermediate"
    return "Basic"


# ─── Main Detection Function ─────────────────────────────────────────────

def detect_technologies(url: str) -> dict:
    """Main detection function. Takes URL, returns full tech report."""
    start_time = time.time()

    # Fetch website
    html, headers, final_url, response_time = fetch_website(url)

    # Detect technologies
    detected = detect_from_html(html, headers)
    meta = extract_page_meta(html)

    # Count total
    total = sum(len(techs) for techs in detected.values())

    return {
        "success": True,
        "url": final_url or url,
        "domain": re.sub(r"^https?://(www\.)?", "", (final_url or url).rstrip("/")),
        "scan_time": f"{time.time() - start_time:.1f}s",
        "technologies": detected,
        "total_technologies": total,
        "tech_stack_summary": generate_summary(detected, total),
        "sophistication_level": estimate_sophistication(total),
        "page_title": meta.get("title", ""),
        "meta_generator": meta.get("generator", ""),
        "server_headers": {k: v for k, v in list(headers.items())[:15]},
        "response_time_ms": response_time
    }
