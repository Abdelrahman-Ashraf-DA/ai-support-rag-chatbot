import os
import subprocess
import sys
import time
import requests


def wait_health(url: str, timeout: float = 15.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            if requests.get(url, timeout=1).status_code == 200:
                return
        except Exception:
            time.sleep(0.3)
    raise RuntimeError(f"Server did not become healthy at {url}")


def main() -> int:
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.app.main:app", "--port", "8000"])
    try:
        wait_health("http://localhost:8000/health")

        print("=== SMOKE TEST ===")
        res = subprocess.run([sys.executable, "tests/smoke_test.py"], capture_output=True, text=True)
        print(res.stdout)
        if res.stderr:
            print("STDERR:", res.stderr)
        if res.returncode != 0:
            return res.returncode

        print("=== 7 SCENARIOS (LIVE FASTAPI -> N8N CLOUD) ===")
        scenarios = [
            (1, "What is your return policy?", False),
            (2, "How much is standard shipping and when is it free?", False),
            (3, "Do you offer express shipping in Alexandria?", False),
            (4, "What payment methods do you accept?", False),
            (5, "How can I contact human support?", False),
            (6, "I want an immediate refund for my order now.", True),
            (7, "I want to talk to a human", True),
        ]
        for idx, msg, exp_handoff in scenarios:
            r = requests.post(
                "http://localhost:8000/api/chat",
                json={"session_id": f"e2e-{idx}", "message": msg},
                timeout=30,
            )
            if r.status_code != 200:
                print(f"FAIL S{idx}: HTTP {r.status_code} {r.text}")
                return 1
            d = r.json()
            preview = d["answer"].replace("\n", " ")[:110]
            print(f"PASS S{idx}: handoff={d['handoff']} (exp {exp_handoff}) | {preview}")
            if d["handoff"] != exp_handoff:
                print(f"FAIL S{idx}: handoff mismatch")
                return 1
    finally:
        proc.terminate()
        proc.wait(timeout=5)

    print("=== SCENARIO 8 (502 ON BROKEN N8N) ===")
    env8 = os.environ.copy()
    env8["N8N_WEBHOOK_URL"] = "https://depii2026.app.n8n.cloud/webhook/does-not-exist-404"
    env8["USE_MOCK_N8N"] = "false"
    proc2 = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.app.main:app", "--port", "8001"], env=env8)
    try:
        wait_health("http://localhost:8001/health")
        r8 = requests.post(
            "http://localhost:8001/api/chat",
            json={"session_id": "e2e-8", "message": "hello"},
            timeout=15,
        )
        print("PASS S8:", r8.status_code, r8.text)
        if r8.status_code != 502 or r8.json().get("detail") != "n8n unavailable":
            print("FAIL S8: expected 502 n8n unavailable")
            return 1
    finally:
        proc2.terminate()
        proc2.wait(timeout=5)

    print("ALL 8 LIVE E2E SCENARIOS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
