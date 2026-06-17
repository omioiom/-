"""
3_check_endpoint_headers.py
(A) Apps Script doGet 무인증 집계 누출 확인 (GET only)
(B) 메인 사이트 보안 헤더 점검
비파괴: GET만. 쓰기 없음.
실행: python3 3_check_endpoint_headers.py
"""
import json
import urllib.request
from common import fetch, extract_client_data, TARGET

print("=" * 60)
print("[A] 엔드포인트 doGet 무인증 응답")
print("=" * 60)
_, _, html = fetch(TARGET)
url = extract_client_data(html)["script_url"]
print("URL:", url)
try:
    # Apps Script는 302 -> googleusercontent 로 리다이렉트(기본 follow)
    req = urllib.request.Request(url, headers={"User-Agent": "sec-test/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read().decode("utf-8", "replace")
    print("응답:", body[:500])
    try:
        j = json.loads(body)
        print("→ JSON 파싱됨. counts/total 노출 =", "counts" in j or "total" in j)
        print("  (신청 시작 후엔 프로그램별 실시간 인원이 무인증으로 노출됨)")
    except Exception:
        print("→ JSON 아님(아래 원문 확인)")
except Exception as e:
    print("요청 실패:", e)

print()
print("=" * 60)
print("[B] 메인 사이트 보안 헤더")
print("=" * 60)
_, headers, _ = fetch(TARGET)
hl = {k.lower(): v for k, v in headers.items()}
checks = {
    "strict-transport-security": "HSTS (전송보안)",
    "content-security-policy": "CSP (XSS/인젝션 방어)",
    "x-frame-options": "클릭재킹 방어",
    "x-content-type-options": "MIME 스니핑 방어",
    "referrer-policy": "리퍼러 보호",
    "permissions-policy": "권한 정책",
}
for k, desc in checks.items():
    status = "있음 ✅" if k in hl else "없음 ❌"
    print(f"  {desc:24s}: {status}")
print()
print("판정: ❌ 많을수록 헤더 보강 필요. CSP/x-frame-options 없으면 우선순위.")
