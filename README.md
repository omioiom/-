# 수강신청 사이트 보안 테스트 (비파괴 전용)

대상: https://taupe-alpaca-1da8c0.netlify.app/
원칙: **읽기(GET) + 로컬 계산만.** 시트에 쓰는 코드 없음. 외부 패키지 불필요(파이썬3 표준 라이브러리만).

## 실행

```bash
cd ~/Downloads/ttttt

python3 1_dump_secrets.py            # 클라 노출 비밀 + 명부 구조
python3 2_crack_pii.py               # ★ PII 복원 시도 (1반, 빠름)
python3 2_crack_pii.py 1 2 3         #   여러 반
python3 2_crack_pii.py all           #   전체 (느림)
python3 3_check_endpoint_headers.py  # doGet 누출 + 보안헤더
python3 4_spoof_dryrun.py            # 위조/인젝션 payload (전송 안 함)
```

## 파일별 검증 항목

| 파일 | 검증 | 취약 판정 |
|------|------|-----------|
| 1 | 솔트·접속코드·엔드포인트·명부가 클라에 노출? | 값이 보이면 취약 |
| 2 | 공개 해시로 이름+생일 복원되나? | 1명이라도 복원 = 취약 |
| 3 | doGet 무인증 집계 누출 / 보안헤더 | JSON 노출·❌헤더 |
| 4 | 시트 컬럼 구조·위조 payload (드라이런) | 서버검증 없으면 위조 가능 |

## 비파괴 보장
- 1·2·3: GET 1회 후 전부 로컬 계산. 서버 상태 변경 없음.
- 4: payload를 **출력만** 함. `SEND=False` + 하드 차단으로 POST 불가.
- 위조/사전신청/인젝션을 실제로 확인하려면 **본인 소유 테스트 시트**에서만 직접 할 것.

## 고칠 때 핵심 (모든 결함의 뿌리)
검증·비밀·집계를 **서버(Apps Script doPost)**로 옮길 것:
1. STUDENT_HASH·SALT를 클라에서 제거 → 서버 검증
2. 생년월일을 인증요소로 쓰지 말고 1회용 토큰 발급
3. doPost: 토큰·시각(OPEN~CLOSE)·정원·중복·학번↔이름 검사
4. name/programName 앞 `= + - @` 이스케이프(수식 인젝션 차단)
5. doGet 인증 추가, 레이트리밋
6. 클라 카운트다운·정원은 UI용일 뿐 신뢰 금지
```
# -
