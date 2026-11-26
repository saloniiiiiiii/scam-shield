import re
import joblib

# Load the trained model once
model = joblib.load("scam_model.joblib")

# Real domains of banks and companies (links to these are fine)
OFFICIAL_DOMAINS = [
    "sbi.co.in", "onlinesbi.sbi", "hdfcbank.com", "icicibank.com",
    "axisbank.com", "paytm.com", "amazon.in", "amazon.com",
    "flipkart.com", "jio.com", "airtel.in", "uidai.gov.in",
    "incometax.gov.in", "npci.org.in",
]

BRAND_NAMES = ["sbi", "hdfc", "icici", "axis", "paytm", "amazon",
               "flipkart", "jio", "airtel", "phonepe", "gpay", "uidai"]
SCAMMY_WORDS = ["refund", "kyc", "verify", "secure", "login",
                "update", "reward", "claim", "prize"]
SHORTENERS = ["bit.ly", "tinyurl.com", "t.co", "goo.gl", "cutt.ly", "rb.gy", "is.gd"]
BAD_ENDINGS = (".xyz", ".top", ".click", ".live", ".site", ".online",
               ".link", ".icu", ".vip", ".buzz")

# Pattern that finds website addresses inside a message
URL_PATTERN = re.compile(
    r"(?:https?://)?(?:www\.)?"
    r"([a-z0-9][a-z0-9\-]*(?:\.[a-z0-9\-]+)*"
    r"\.(?:com|in|net|org|xyz|top|click|live|site|online|link|icu|vip|buzz|info|co|ly|app|me|gov|sbi))\b",
    re.IGNORECASE,
)


def is_official(domain):
    return any(domain == d or domain.endswith("." + d) for d in OFFICIAL_DOMAINS)


def check_link(domain):
    """Returns a list of reasons why this website looks suspicious."""
    reasons = []
    if is_official(domain):
        return reasons
    if domain in SHORTENERS:
        reasons.append(f"{domain} is a link shortener that hides the real website")
    if domain.endswith(BAD_ENDINGS):
        reasons.append(f"{domain} uses an ending often used by scam sites")
    if any(brand in domain for brand in BRAND_NAMES):
        reasons.append(f"{domain} imitates a known brand but is not its official site")
    if domain.count("-") >= 2:
        reasons.append(f"{domain} has many hyphens, common in fake sites")
    if any(word in domain for word in SCAMMY_WORDS):
        reasons.append(f"{domain} contains words like refund/login/verify")
    return reasons


def check_message(text):
    """Main function: returns verdict, score, and reasons."""
    ml_score = model.predict_proba([text])[0][1]

    link_reasons = []
    for domain in URL_PATTERN.findall(text):
        link_reasons += check_link(domain.lower())

    # Each suspicious-link reason adds 20 points, up to 40
    score = min(1.0, ml_score + 0.2 * min(len(link_reasons), 2))

    if score >= 0.70:
        verdict = "SCAM"
    elif score >= 0.40:
        verdict = "SUSPICIOUS"
    else:
        verdict = "SAFE"

    return {"verdict": verdict, "score": score,
            "ml_score": ml_score, "link_reasons": link_reasons}


if __name__ == "__main__":
    samples = [
        "Rs 2000 debited from your HDFC account ending 8841 on 20 Nov. Not you? Call the number on your card",
        "Dear user, a refund is waiting for you. Login at sbi-refund-india.com",
        "Your KYC is pending. Update at bit.ly/3xKyc99 today",
        "Your electricity bill is due. Pay on the official site onlinesbi.sbi",
        "Hey, are we meeting at 5?",
    ]
    for s in samples:
        r = check_message(s)
        print(f"{r['verdict']} ({r['score'] * 100:.0f}%) -> {s[:60]}")
        for reason in r["link_reasons"]:
            print("     - " + reason)