"""
common.py - 공통 유틸 (라이브 페이지에서 클라이언트 노출값 추출)
비파괴: HTTP GET만 수행. 어떤 쓰기/POST도 하지 않음.
표준 라이브러리만 사용 (requests 등 외부 패키지 불필요).
"""
import re
import json
import urllib.request

TARGET = "https://taupe-alpaca-1da8c0.netlify.app/"


def fetch(url, method="GET"):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": "sec-test/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, dict(r.headers), r.read().decode("utf-8", "replace")


def extract_client_data(html):
    """인라인 JS에서 비밀/명부 추출."""
    def grab(pattern, default=None):
        m = re.search(pattern, html)
        return m.group(1) if m else default

    salt = grab(r"HASH_SALT\s*=\s*'([^']*)'")
    gate = grab(r"GATE_CODE\s*=\s*'([^']*)'")
    script_url = grab(r"SCRIPT_URL\s*=\s*'([^']*)'")
    open_t = grab(r"OPEN\s*=\s*new Date\('([^']*)'\)")
    close_t = grab(r"CLOSE\s*=\s*new Date\('([^']*)'\)")

    m = re.search(r"STUDENT_HASH\s*=\s*(\{.*?\});", html, re.S)
    hashes = json.loads(m.group(1)) if m else {}

    return {
        "salt": salt,
        "gate_code": gate,
        "script_url": script_url,
        "open": open_t,
        "close": close_t,
        "hashes": hashes,
    }


if __name__ == "__main__":
    status, _, html = fetch(TARGET)
    print("HTTP", status, "len", len(html))
    d = extract_client_data(html)
    d2 = {k: v for k, v in d.items() if k != "hashes"}
    d2["hash_count"] = len(d["hashes"])
    print(json.dumps(d2, ensure_ascii=False, indent=2))
