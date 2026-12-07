import sys
import requests

BASE = "http://localhost:8000"
ok = True


def check(name, cond, extra=""):
    global ok
    status = "PASS" if cond else "FAIL"
    print(status, "-", name, extra)
    ok = ok and cond


try:
    r = requests.get(BASE + "/health", timeout=10)
    check("health", r.status_code == 200 and r.json().get("status") == "ok", r.text[:120])

    r = requests.post(BASE + "/api/rag/search", json={"query": "return policy", "top_k": 2}, timeout=60)
    body = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
    check("rag/search shape", r.status_code == 200 and "chunks" in body, str(body)[:150])

    r = requests.post(
        BASE + "/api/chat",
        json={"session_id": "smoke-1", "message": "What is your return policy?"},
        timeout=90,
    )
    j = r.json() if r.status_code == 200 else {}
    check("chat shape", r.status_code == 200 and {"answer", "sources", "handoff"} <= set(j.keys()), str(j)[:180])

    r = requests.get(BASE + "/api/documents", timeout=10)
    check("documents list", r.status_code == 200 and isinstance(r.json(), list), r.text[:120])

    r = requests.get(BASE + "/api/admin/messages?limit=5", timeout=10)
    check("admin messages", r.status_code == 200 and isinstance(r.json(), list), r.text[:120])

    r = requests.get(BASE + "/api/admin/handoffs", timeout=10)
    check("admin handoffs", r.status_code == 200 and isinstance(r.json(), list), r.text[:120])

except Exception as e:
    print("FAIL - exception:", e)
    ok = False

sys.exit(0 if ok else 1)
