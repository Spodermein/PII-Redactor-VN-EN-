import regex as re
from typing import List, Dict

PHONE_RE = re.compile(r"(?<!\d)(\+?84|0)\s?(\d[\s\-]?){8,10}\b", re.I)
EMAIL_RE = re.compile(r"\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b", re.I)
DATE_RE  = re.compile(r"\b(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4})\b")

NAME_MAX_TOKENS = 5  # allow 1–3 tokens for names
NAME_TOKEN = r"[A-ZÀ-Ỹ](?:[\p{L}’'\-]+)?"
EN_SUFFIX = r"(?:st\.?|street|rd\.?|road|ave\.?|avenue|blvd\.?|lane|ln\.?|dr\.?|drive|ct\.?|court)"
VN_HINTS  = r"(đường|phố|phường|quận|huyện|tỉnh|thành phố)"

DATE_VI_PHRASE_RE = re.compile(
    r"""
    \b
    (ngày|ngay)\s+\d{1,2}\s+
    (tháng|thang)\s+\d{1,2}\s+
    (năm|nam)\s+\d{2,4}
    \b
    """,
    re.IGNORECASE | re.UNICODE | re.VERBOSE,
)



CONTEXT_NAME_RE = re.compile(
    rf"""
    (?:
      \b(tên\s+tôi\s+là|tôi\s+là|tôi\s+tên|my\s+name\s+is)\b
    )\s+
    (?P<name>
      {NAME_TOKEN}
      (?:\s+{NAME_TOKEN}){{0,{NAME_MAX_TOKENS-1}}}
    )
    (?=\s*[^\p{{L}}]|$)   # boundary/lookahead so trailing punctuation doesn't chop the name
    """,
    re.IGNORECASE | re.UNICODE | re.VERBOSE,
)

# 1) English-style address: <number> <street name> <suffix>
EN_SUFFIX = r"(?:st\.?|street|rd\.?|road|ave\.?|avenue|blvd\.?|lane|ln\.?|dr\.?|drive|ct\.?|court)"
EN_ADDRESS_RE = re.compile(
    rf"\b(?P<num>\d{{1,5}})\s+(?P<name>[\p{{L}}'’\-\.]+(?:\s+[\p{{L}}'’\-\.]+){{0,3}})\s+(?P<suf>{EN_SUFFIX})\.?\b",
    re.I | re.UNICODE,
)

# 2) Vietnamese address hints (looser, but bounded)
VN_HINTS = r"(đường|phố|phường|quận|huyện|tỉnh|thành phố)"
VN_ADDRESS_RE = re.compile(
    rf"\b(?=[\p{{L}}\d'’\.\- ,/]{{6,80}}\b)(?=.*\d)[\p{{L}}\d'’\.\- ,/]*?(?:{VN_HINTS})[\p{{L}}\d'’\.\- ,/]*",
    re.I | re.UNICODE,
)

def find_rules(text: str) -> List[Dict]:
    spans: List[Dict] = []
    def add(kind, m, conf):
        spans.append({"type": kind, "start": m.start(), "end": m.end(), "confidence": conf})

    for m in EMAIL_RE.finditer(text): add("EMAIL", m, 0.99)
    for m in PHONE_RE.finditer(text): add("PHONE", m, 0.98)
    for m in DATE_RE.finditer(text):  add("DATE",  m, 0.80)
    for m in EN_ADDRESS_RE.finditer(text): add("ADDRESS", m, 0.85)   # higher confidence (precise)
    for m in VN_ADDRESS_RE.finditer(text): add("ADDRESS", m, 0.70)   # looser fallback
    # Contextual NAME (stronger signal)
    for m in CONTEXT_NAME_RE.finditer(text):
        # span = just the captured name
        name_span = m.span("name")
        spans.append({"type": "NAME", "start": name_span[0], "end": name_span[1], "confidence": 0.85})

    for m in DATE_VI_PHRASE_RE.finditer(text):
        spans.append({"type": "DATE", "start": m.start(), "end": m.end(), "confidence": 0.90})

    # Weak NAME (kept conservative to avoid hitting street names)
    NAME_WEAK_RE = re.compile(
        r"\b([A-ZÀ-Ỹ][\p{L}’'\-]+(?:\s+[A-ZÀ-Ỹ][\p{L}’'\-]+)+)\b", re.UNICODE
    )
    for m in NAME_WEAK_RE.finditer(text): add("NAME", m, 0.35)
    for m in CONTEXT_NAME_RE.finditer(text):
        ns = m.span("name")
        spans.append({"type":"NAME","start":ns[0],"end":ns[1],"confidence":0.85})

    return spans
