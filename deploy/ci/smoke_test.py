"""Smoke test the deployed web app: page, service worker version, models, one translation each way.

    python deploy/ci/smoke_test.py https://leviathan3311--loiban.us-east.modal.run
"""

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SYSTEM = ("Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam "
          "(Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích.")
TO_MONG = "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):\n"
TO_VI = "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:\n"


def get(url: str, timeout: int = 60) -> str:
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return r.read().decode("utf-8")


def translate(base: str, prompt: str) -> str:
    body = json.dumps({"messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
                       "max_tokens": 128, "temperature": 0}).encode()
    req = urllib.request.Request(base + "/v1/chat/completions", body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["choices"][0]["message"]["content"].strip()


def main() -> None:
    base = sys.argv[1].rstrip("/")
    failures = []

    want = re.search(r"VERSION = '([^']+)'", (ROOT / "mobile_app_pkg/www/sw.js").read_text()).group(1)
    live = re.search(r"VERSION = '([^']+)'", get(base + "/sw.js"))
    print("service worker:", live and live.group(1), "(repo:", want + ")")
    if not live or live.group(1) != want:
        failures.append(f"live sw.js is {live and live.group(1)}, repo has {want}")
    if "Lời Bản" not in get(base + "/index.html"):
        failures.append("index.html does not look like Lời Bản")

    deadline = time.time() + 900  # cold start loads 4 models
    while True:
        health = json.loads(get(base + "/api/health", timeout=300))
        if health.get("ok") or time.time() > deadline:
            break
        time.sleep(15)
    print("health:", health)
    if not health.get("ok"):
        failures.append(f"models not ready: {health.get('engines')}")
    else:
        mong = translate(base, TO_MONG + "Số điện thoại của tôi là 0912345678.")
        print("vi→mvn:", mong)
        if "0912345678" not in mong:
            failures.append("vi→mvn dropped the phone number")
        vi = translate(base, TO_VI + "Cur xar uô thẻ căn cước.")
        print("mvn→vi:", vi)
        if not vi:
            failures.append("mvn→vi returned nothing")

    if failures:
        sys.exit("FAILED: " + "; ".join(failures))
    print("OK")


if __name__ == "__main__":
    main()
