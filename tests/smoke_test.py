import sys
import requests

BASE = "http://localhost:8000"
ok = True


def check(name, cond, extra=""):
    global ok
    print(("PASS" if cond else "FAIL"), "-", name, extra)
    ok = ok and cond


try:
    r = requests.get(BASE + "/health", timeout=10)
    check("health", r.status_code == 200 and r.json().get("status") == "ok")

    r = requests.post(
        BASE + "/api/rag/search",
        json={"query": "return policy", "top_k": 2},
        timeout=60,
    )
    j_rag = r.json() if r.status_code == 200 else {}
    check("rag/search shape", r.status_code == 200 and "chunks" in j_rag and len(j_rag["chunks"]) >= 1)

    r = requests.post(
        BASE + "/api/chat",
        json={"session_id": "smoke-1", "message": "What is your return policy?"},
        timeout=90,
    )
    j = r.json() if r.status_code == 200 else {}
    check(
        "chat shape",
        r.status_code == 200 and {"session_id", "answer", "sources", "handoff"} <= set(j.keys()),
        str(j)[:150],
    )

    r = requests.post(
        BASE + "/api/chat",
        json={"session_id": "smoke-1", "message": "   "},
        timeout=10,
    )
    check("empty message 422", r.status_code == 422)

    r = requests.get(BASE + "/api/documents", timeout=10)
    check("documents list", r.status_code == 200 and isinstance(r.json(), list))

    r = requests.get(BASE + "/api/admin/messages?limit=5", timeout=10)
    check("admin messages", r.status_code == 200 and isinstance(r.json(), list))

    r = requests.get(BASE + "/api/admin/handoffs", timeout=10)
    check("admin handoffs", r.status_code == 200 and isinstance(r.json(), list))
except Exception as e:
    print("FAIL - exception:", e)
    ok = False

sys.exit(0 if ok else 1)
