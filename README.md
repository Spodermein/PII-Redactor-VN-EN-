PII Redactor (VN/EN)

Small, fast, audit-safe service that redacts PII in Vietnamese/English support texts and can optionally rewrite text to preserve analytics utility.

Why this project (in one paragraph)

Companies keep chats/emails full of PII (names, phones, addresses, emails, dates). Regulations (GDPR/PDPA/SOC2) and vendor contracts often require de-identification before the data is used in analytics or fed to LLMs. This service finds PII, masks it according to policy, optionally paraphrases while preserving meaning, and logs an audit trail—all with a simple FastAPI endpoint, tiny models, and guardrails.

Features

Hybrid detection: rules/regex + contextual Vietnamese cues + tiny NER (spaCy/HF).

Policy-driven masking: full / partial / hash (deterministic pseudonyms with salt).

Optional LLM:

Adjudicator for low-confidence spans (confirm/reject + type).

Rewrite mode to paraphrase with placeholders for analytics.

Audit & metrics: per-request timings, spans, policy version, audit id.

Batch-friendly: ready for CSV/NDJSON pipelines and storage adapters.

Security-aware: input limits, configurable policies, deterministic hashing.

Quickstart
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm             # optional for English NER
uvicorn app.main:app --reload --port 8000


Test:

curl -s -X POST http://localhost:8000/redact \
 -H "Content-Type: application/json" \
 -d '{"text":"Chào, tôi là Khoa, sđt 0451-872-776, địa chỉ 97 Franklin St.","language":"vi","mode":"mask"}' | jq .

API
POST /redact

Request

{ "text": "string", "language": "vi|en", "policy": "default", "mode": "mask|rewrite" }


Response

{
  "redacted_text": "string",
  "spans": [{"type":"PHONE","start":0,"end":10,"confidence":0.98,"mask":"[PHONE]"}],
  "utility_score": 0.91,
  "timings": {"total_ms": 24.7, "mask_ms": 8.3},
  "policy_version": "1",
  "audit_id": "54c39eee44f5"
}

![alt text](image.png)

Notes

mode=mask (default) only masks.

mode=rewrite triggers the rewrite step (LLM stub is provided; wire your provider).

utility_score is null unless rewrite is enabled (recommend embedding cosine).

Policy

policies/default.yaml controls masking and thresholds:

version: 1
mask: { NAME:"[NAME]", PHONE:"[PHONE]", EMAIL:"[EMAIL]", ADDRESS:"[ADDRESS]", ID:"[ID]", DATE:"[DATE]" }
strategy: { NAME:"full", PHONE:"full", EMAIL:"full", ADDRESS:"full", ID:"hash", DATE:"full" }
partial: { keep_start: 2, keep_end: 2 }
hash: { algo:"sha256", salt_env:"REDACT_SALT" }
rewrite: { enabled: true, target_similarity: 0.90 }
languages: ["vi","en"]
thresholds: { ner_confidence: 0.70, escalate_to_llm: 0.50 }


Strategy per entity: full | partial | hash (deterministic pseudonyms).

Thresholds decide when to ask the LLM adjudicator.

How it works

NLP detectors

Regex for PHONE/EMAIL/DATE and EN/VN address patterns (incl. cues like “ở/tại 8 Trần Hưng Đạo”).

Context NAME cues (e.g., “tôi/tui là…”, “tên tôi là…”).

Tiny NER (spaCy/HF) for what rules miss.

Adjudication (optional LLM)

Only for low-confidence spans; returns {is_pii, type, confidence}.

Masking Engine

Overlap resolution by priority + confidence (PHONE/EMAIL > ADDRESS > NAME).

Apply policy (full/partial/hash).

Return audit id + timings.

Rewrite mode (optional LLM)

Paraphrase while preserving placeholders; compute utility via embeddings.

Evaluation
Test cases

A ready-made eval/sample.jsonl is provided (VN/EN names, phones, emails, dates, addresses, and negatives).
Run:

python eval/metrics.py --file eval/sample.jsonl

Metrics

Span F1 (per entity) – upgradeable to IoU matching for partial overlaps.

Ablations: Rules-only vs Rules+NER vs Rules+NER+LLM.

Latency: scripts/benchmark.py reports p50/p95.

Deployment
Docker
docker build -t pii-redactor .
docker run -p 8000:8000 pii-redactor

Env vars

REDACT_SALT – salt for deterministic hashes (if strategy: hash is used).

Provider keys if you wire the LLM in redactor/llm.py.

Security & Privacy

No logs of full text in production (configure to store only masked text and span offsets).

Pseudonymization via salted hashes (same entity → same token, no plaintext).

Rate limits / size caps to prevent abuse.

Audit chain (prev_hash) for tamper-evident logs (optional enhancement).

Roadmap

Vietnamese HF NER (lightweight) with tests.

Embedding-based utility_score (MiniLM or equivalent).

Batch endpoints (/batch) and SSE streaming for long docs.

Prometheus metrics (/metrics) + Grafana dashboard.

Web UI: paste/upload → highlight → download (CSV/JSON) + policy switcher.

CI: pytest + coverage badge; pre-commit (ruff/black/isort).

Contributing

PRs welcome! Please add/extend cases in eval/sample.jsonl and cover with pytest.

License

MIT (see LICENSE if included).