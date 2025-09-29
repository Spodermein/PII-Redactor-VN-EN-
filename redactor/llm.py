from typing import List, Dict, Optional

ADJUDICATE_PROMPT = """You receive a text and a candidate span. Decide if it's PII.
Return JSON: {"is_pii": true|false, "type": "NAME|PHONE|EMAIL|ADDRESS|ID|DATE", "confidence": 0..1}
Text: {text}
Span: {span}
Policy: {policy}
"""

REWRITE_PROMPT = """Rewrite the text to preserve meaning for analytics, but replace PII with the given placeholders.
Use clear Vietnamese if input is Vietnamese, or English otherwise. Do not add new facts.
Text: {text}
Placeholders: {placeholders}
"""

def adjudicate_low_confidence(text: str, span_text: str, policy: dict) -> Optional[Dict]:
    # TODO: plug in your LLM call (OpenAI/other) and parse structured JSON
    return None

def rewrite_with_placeholders(text: str, placeholders: Dict[str, List[str]]) -> str:
    # TODO: implement with an LLM; fallback returns masked text
    return text
