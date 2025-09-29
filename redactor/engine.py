import hashlib, time
from typing import Dict, List, Tuple
from rapidfuzz import fuzz
from .rules import find_rules
from .ner import NER
from .llm import adjudicate_low_confidence, rewrite_with_placeholders

ENTITY_PRIORITY = {
    "EMAIL": 5,
    "PHONE": 5,
    "ID": 4,
    "ADDRESS": 3,
    "DATE": 2,
    "NAME": 1,
}


def load_policy(name: str) -> Dict:
    import yaml, pathlib
    p = pathlib.Path(__file__).resolve().parents[1] / "policies" / f"{name}.yaml"
    return yaml.safe_load(p.read_text())

def mask_piece(s: str, strategy: str, mask_token: str, partial_keep=(2, 2)):
    if strategy == "full":
        return mask_token
    if strategy == "partial":
        a, b = partial_keep
        return s[:a] + mask_token + s[-b:] if len(s) > a + b else mask_token
    if strategy == "hash":
        h = hashlib.sha256(s.encode()).hexdigest()[:10]
        return f"{mask_token}#{h}"
    return mask_token

def apply_spans(text: str, spans: List[Dict], policy: Dict) -> Tuple[str, List[Dict], Dict[str, List[str]]]:
    # Resolve overlaps by highest confidence, then apply masking
    # was: spans = sorted(spans, key=lambda x:(x["start"], -(x["confidence"])))
    spans = sorted(
        spans,
        key=lambda s: (-(ENTITY_PRIORITY.get(s["type"], 0)), -s["confidence"], s["start"])
    )

    chosen, used = [], [False] * len(text)
    for sp in spans:
        if any(used[i] for i in range(sp["start"], sp["end"])):
            continue
        for i in range(sp["start"], sp["end"]):
            used[i] = True
        chosen.append(sp)

    out = []
    placeholders: Dict[str, List[str]] = {}
    chunks = []
    last = 0
    for sp in sorted(chosen, key=lambda x: x["start"]):
        chunks.append(text[last: sp["start"]])
        raw = text[sp["start"]: sp["end"]]
        token = policy["mask"].get(sp["type"], "[PII]")
        strat = policy["strategy"].get(sp["type"], "full")
        masked = mask_piece(raw, strat, token, (policy["partial"]["keep_start"], policy["partial"]["keep_end"]))
        chunks.append(masked)
        out.append({**sp, "mask": token})
        placeholders.setdefault(sp["type"], []).append(token)
        last = sp["end"]
    chunks.append(text[last:])
    return "".join(chunks), out, placeholders

def redact(text: str, language="vi", policy_name="default", mode="mask") -> Dict:
    t0 = time.time()
    pol = load_policy(policy_name)
    spans = find_rules(text) + NER.predict(text, language)

    # Escalate low-confidence spans to LLM (stubbed)
    # low = [s for s in spans if s["confidence"] < pol["thresholds"]["ner_confidence"]]
    # for s in low: ... call adjudicator and adjust spans

    masked_text, spans_final, placeholders = apply_spans(text, spans, pol)
    t_mask = time.time()

    utility = None
    if mode == "rewrite" and pol.get("rewrite", {}).get("enabled", False):
        rewritten = rewrite_with_placeholders(masked_text, placeholders)
        redacted_text = rewritten
        utility = fuzz.token_set_ratio(text, redacted_text) / 100.0  # proxy; replace with embeddings
    else:
        redacted_text = masked_text

    audit_id = hashlib.sha256((redacted_text + str(spans_final)).encode()).hexdigest()[:12]
    return {
        "redacted_text": redacted_text,
        "spans": spans_final,
        "utility_score": utility,
        "timings": {"total_ms": round((time.time() - t0) * 1000, 2), "mask_ms": round((t_mask - t0) * 1000, 2)},
        "policy_version": str(pol.get("version", "1")),
        "audit_id": audit_id,
    }
