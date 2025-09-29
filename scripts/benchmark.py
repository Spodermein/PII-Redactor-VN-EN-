import time, json
import http.client

HOST = "localhost"
PORT = 8000

payloads = [
    {"text":"Chào, tôi là Khoa, sđt 0451-872-776, địa chỉ 97 Franklin St.","language":"vi","mode":"mask"},
    {"text":"My email is jane.doe@example.com and I live on 10 Test Road.","language":"en","mode":"mask"},
]

conn = http.client.HTTPConnection(HOST, PORT)
latencies = []
for p in payloads * 20:
    t0 = time.time()
    conn.request("POST", "/redact", body=json.dumps(p), headers={"Content-Type":"application/json"})
    r = conn.getresponse(); r.read()
    latencies.append((time.time()-t0)*1000)

latencies.sort()
p50 = latencies[len(latencies)//2]
p95 = latencies[int(len(latencies)*0.95)]
print(f"p50: {p50:.1f} ms  p95: {p95:.1f} ms")
