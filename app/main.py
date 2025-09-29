from fastapi import FastAPI
from fastapi.responses import HTMLResponse, Response
from .schemas import RedactRequest, RedactResponse
from redactor.engine import redact

app = FastAPI(title="PII Redactor (VN/EN)")

# --- API ---
@app.post("/redact", response_model=RedactResponse)
def redact_api(req: RedactRequest):
    result = redact(req.text, language=req.language, policy_name=req.policy, mode=req.mode)
    return result

# --- Minimal homepage to test quickly ---
@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PII Redactor</title></head>
<body style="font-family:system-ui;max-width:720px;margin:40px auto;line-height:1.5">
  <h1>PII Redactor (VN/EN)</h1>
  <p>Paste text and click Redact. This just calls <code>POST /redact</code> on the same server.</p>
  <textarea id="t" rows="8" style="width:100%;">Chào, tôi là Khoa, sđt 0451-872-776, địa chỉ 97 Franklin St.</textarea>
  <div style="margin:12px 0;">
    <label>Language: <select id="lang"><option value="vi" selected>vi</option><option value="en">en</option></select></label>
    <label style="margin-left:12px;">Mode: <select id="mode"><option value="mask" selected>mask</option><option value="rewrite">rewrite</option></select></label>
    <button id="go" style="margin-left:12px;">Redact</button>
  </div>
  <pre id="out" style="background:#111;color:#eee;padding:12px;border-radius:8px;white-space:pre-wrap;"></pre>
<script>
document.getElementById('go').onclick = async () => {
  const text = document.getElementById('t').value;
  const language = document.getElementById('lang').value;
  const mode = document.getElementById('mode').value;
  const res = await fetch('/redact', {
    method: 'POST',
    headers: {'Content-Type':'application/json'},
    body: JSON.stringify({ text, language, mode })
  });
  const data = await res.json();
  document.getElementById('out').textContent = JSON.stringify(data, null, 2);
};
</script>
</body></html>
"""

# --- Silence favicon 404s ---
@app.get("/favicon.ico")
def favicon():
    # Return empty 204 to avoid console errors (add a real icon later if you want)
    return Response(status_code=204)
