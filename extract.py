"""Extract and normalize five kinds of information from Korean text."""
from datetime import date
import re
from urllib.parse import urlsplit, urlunsplit

# Common ASCII mailbox names and dotted domains. Domain labels allow internal hyphens.
EMAIL = re.compile(r"(?<![\w.+%-])([A-Za-z\d_+%'-]+(?:\.[A-Za-z\d_+%'-]+)*@[A-Za-z\d](?:[A-Za-z\d-]*[A-Za-z\d])?(?:\.[A-Za-z\d](?:[A-Za-z\d-]*[A-Za-z\d])?)*\.[A-Za-z]{2,})(?![\w-]|\.[\w])")
# Korean city/mobile numbers, contiguous or separated. Accept the international +82 prefix.
PHONE = re.compile(r"(?<![\d+])(?:\+82[ .-]?|0)(?:\(?((?:1[016789])|2|[3-6][1-5]|70)\)?)[ .-]?(\d{3,4})[ .-]?(\d{4})(?!\d)")
# ISO/slash/dot variants with consistent delimiter and Korean year/month/day markers.
DATE = re.compile(r"(?<!\d)(?:(\d{4})([-/.])(\d{1,2})\2(\d{1,2})|(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일)(?!\d)")
# Integer amounts with a currency mark. For won, allow Korean large and small units.
DIGITS = r"(?:\d{1,3}(?:,\d{3})+|\d+)"
KOREAN_AMOUNT = rf"{DIGITS}(?:\s*[조억만천백십]\s*(?:{DIGITS})?)*"
AMOUNT = re.compile(rf"(?<![\d.,])(?:(?P<dollar>\$\s*{DIGITS})(?![\d,.])|(?P<signedwon>₩\s*{DIGITS})(?![\d,.])|(?P<won>{KOREAN_AMOUNT})\s*원)")
# HTTP(S) and www forms, stopping at whitespace, quotes, or enclosing markup.
URL = re.compile(r"""(?<![\w@])(?:https?://|www\.)[^\s<>"'\x60]+""", re.IGNORECASE)

SMALL = {"십": 10, "백": 100, "천": 1000}
LARGE = {"만": 10_000, "억": 100_000_000, "조": 1_000_000_000_000}


def won_value(text):
    number, subtotal, total = None, 0, 0
    for part in re.findall(r"\d+|[조억만천백십]", text.replace(",", "")):
        if part.isdecimal():
            number = int(part)
        elif part in SMALL:
            subtotal += (1 if number is None else number) * SMALL[part]
            number = None
        else:
            combined = subtotal + (number or 0)
            total += (combined or 1) * LARGE[part]
            number, subtotal = None, 0
    return total + subtotal + (number or 0)


def normalize_url(text):
    text = text.rstrip(".,!?:;。！？，")
    while text.endswith(")") and text.count(")") > text.count("("):
        text = text[:-1].rstrip(".,!?:;。！？，")
    while text.endswith("]") and text.count("]") > text.count("["):
        text = text[:-1]
    try:
        parts = urlsplit(text if "://" in text else "https://" + text)
        if parts.hostname is None or "." not in parts.hostname:
            return None
        return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path, parts.query, parts.fragment))
    except ValueError:
        return None


def extract(text):
    result = {key: [] for key in ("email", "phone", "date", "amount", "url")}
    for match in EMAIL.finditer(text):
        local, domain = match[1].rsplit("@", 1)
        result["email"].append(f"{local}@{domain.lower()}")
    for match in PHONE.finditer(text):
        result["phone"].append(f"0{match[1]}-{match[2]}-{match[3]}")
    for match in DATE.finditer(text):
        year, month, day = (match[1], match[3], match[4]) if match[1] else match.groups()[4:]
        try:
            result["date"].append(date(int(year), int(month), int(day)).isoformat())
        except ValueError:
            continue
    for match in AMOUNT.finditer(text):
        if match["dollar"]:
            result["amount"].append({"currency": "USD", "value": int(re.sub(r"[^0-9]", "", match["dollar"]))})
        elif match["signedwon"]:
            result["amount"].append({"currency": "KRW", "value": int(re.sub(r"[^0-9]", "", match["signedwon"]))})
        else:
            result["amount"].append({"currency": "KRW", "value": won_value(match["won"])})
    for match in URL.finditer(text):
        normalized = normalize_url(match[0])
        if normalized is not None:
            result["url"].append(normalized)
    return result
