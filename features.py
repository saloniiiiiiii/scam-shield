import html
import re

# ---------- 1. Highlighter ----------
# Each kind of risky text gets its own pattern
PATTERNS = [
    ("link", r"(?:https?://)?(?:www\.)?[a-z0-9][a-z0-9\-]*(?:\.[a-z0-9\-]+)*"
             r"\.(?:com|in|net|org|xyz|top|click|live|site|online|link|icu|vip|buzz|info|co|ly|app|me|gov|sbi)(?:/[^\s]*)?"),
    ("secret", r"\b(?:otp|pin|cvv|password|aadhaar|aadhar|pan|card number)\b"),
    ("urgent", r"\b(?:urgent(?:ly)?|immediately|today|tonight|now|within \d+ (?:hours?|hrs?|minutes?)"
               r"|expire[sd]?|blocked|suspended|frozen|last warning|final notice|limited)\b"),
    ("money", r"(?:rs\.?\s?\d[\d,]*|₹\s?\d[\d,]*|\b(?:lakh|crore|fee|reward|cashback|prize|refund|lottery)\b)"),
]
COMBINED = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in PATTERNS), re.IGNORECASE)


def highlight(text):
    """Returns the message as HTML, with risky parts wrapped in colored marks."""
    safe = html.escape(text)  # clean the text first, so it can't inject HTML

    def wrap(match):
        return f'<mark class="hl-{match.lastgroup}">{match.group(0)}</mark>'

    return COMBINED.sub(wrap, safe).replace("\n", "<br>")


# ---------- 2. Scam type detection ----------
SCAM_TYPES = [
    {"name": "Fake KYC / account block",
     "keywords": ["kyc", "pan", "account will be blocked", "account blocked", "suspended", "deactivated", "frozen", "verify your"],
     "how": "Scammers pretend to be your bank and say your account will be blocked unless you 'update' details. The link leads to a fake site that steals your login, card details or OTP."},
    {"name": "Digital arrest / fake officer",
     "keywords": ["cbi", "police", "arrest", "court", "narcotics", "customs", "officer", "case registered", "drug parcel"],
     "how": "Criminals pose as police or CBI officers and say you are in a crime case. They keep you on a video call and demand money to 'clear' it. No real agency arrests anyone over a call."},
    {"name": "Job / work-from-home fraud",
     "keywords": ["work from home", "part time", "per day", "daily", "earn", "telegram", "registration fee", "hiring", "internship", "vacancy", "job"],
     "how": "They promise easy money for simple tasks, then ask for a 'registration fee' or push you to deposit money for 'tasks'. Real employers never charge you to hire you."},
    {"name": "Lottery / prize scam",
     "keywords": ["won", "lottery", "lucky draw", "prize", "congratulations", "winner", "iphone", "lakh"],
     "how": "You are told you won something you never entered for. To 'claim' it, you must pay a fee or share bank details. If you didn't enter, you didn't win."},
    {"name": "UPI / refund trick",
     "keywords": ["upi", "refund", "cashback", "qr code", "scan this", "enter your pin", "payment request", "accidentally sent"],
     "how": "Receiving money never needs your UPI PIN or a QR scan. Scammers send a 'collect request' or QR code, and entering your PIN sends money out of your account."},
    {"name": "Bill / utility disconnection",
     "keywords": ["electricity", "disconnected", "power will be cut", "bill", "fastag", "gas"],
     "how": "A fake message says your power or service will be cut tonight unless you call or pay now. The urgency is the trick. Check your bill in the official app."},
    {"name": "Investment / crypto fraud",
     "keywords": ["invest", "returns", "guaranteed", "double your money", "crypto", "trading", "profit"],
     "how": "They promise huge guaranteed returns and add you to a trading group full of fake success stories. Genuine investments never guarantee profit."},
    {"name": "Courier / customs parcel",
     "keywords": ["parcel", "courier", "clearance", "redelivery", "delivery fee"],
     "how": "A small 'fee' is requested to release a parcel you never ordered. The payment page steals card details or leads to bigger demands."},
]


def detect_scam_type(text):
    """Returns the best-matching scam type, or None if nothing matches."""
    lowered = text.lower()
    best, best_hits = None, 0
    for scam in SCAM_TYPES:
        hits = sum(1 for k in scam["keywords"] if re.search(r"\b" + re.escape(k) + r"\b", lowered))
        if hits > best_hits:
            best, best_hits = scam, hits
    return best