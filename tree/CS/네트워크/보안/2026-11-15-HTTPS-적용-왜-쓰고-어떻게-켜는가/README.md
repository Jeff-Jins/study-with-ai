<!-- supervised: status=studying started=2026-11-15 -->
# HTTPS 적용 - 왜 쓰고 어떻게 켜는가

> 가지: CS / 네트워크 / 보안

## 개념 설명

> 앞 노트 [TLS 기초 - 핸드셰이크와 인증서](../2026-11-10-TLS-기초-핸드셰이크와-인증서/README.md)가 "TLS가 어떻게 동작하나"였다면, 이 노트는 **"그래서 내 사이트에 HTTPS를 왜, 어떻게 켜나"**다.

### 1. 왜 HTTPS를 여는가

평문 HTTP는 요청·응답이 그대로 선로를 지나간다. 사용자 PC ↔ Wi-Fi 공유기 ↔ ISP ↔ 서버 사이의 **누구든** 읽고 바꿀 수 있다.

| 평문 HTTP에서 생기는 일 | HTTPS가 막는 방식 |
|---|---|
| **도청** — 로그인 쿠키, 검색어, 어떤 페이지를 봤는지가 그대로 노출. web.dev: "every unprotected HTTP request can potentially reveal information about your users' behaviors and identities" | **기밀성(Encryption)** — 중간자는 암호문만 본다. 어느 호스트에 붙었는지(SNI, IP)는 보이지만 경로·헤더·본문은 안 보임 |
| **변조/주입** — ISP가 광고를 끼워 넣거나(web.dev가 실제 예로 든다), 공용 Wi-Fi가 악성 스크립트를 끼워 넣음 | **무결성(Integrity)** — 한 바이트라도 바뀌면 복호화가 실패해 연결이 끊긴다 |
| **위장** — 가짜 Wi-Fi가 "naver.com입니다" 하고 가짜 로그인 페이지를 보여줌 | **인증(Authentication)** — 서버 인증서가 CA 서명 체인으로 "진짜 naver.com"임을 증명 |

MDN은 이 셋을 묶어 "HTTPS는 **중간자(MITM) 공격**에 대한 방어"라고 정리한다.

여기에 **실무적인 이유**가 하나 더 붙는다. 브라우저는 HTTPS 페이지만 **보안 컨텍스트(secure context)**로 인정하고, 강력한 API는 그 안에서만 연다:
- Geolocation, `getUserMedia()`(카메라·마이크), Service Worker(PWA·오프라인), Notifications/Push, Web Crypto, WebAuthn(패스키), Clipboard, WebUSB/Bluetooth, Payment Request …
- 이유: 이런 API를 평문에서 열면 **중간자가 그 API를 대신 호출할 수 있다**.
- 예외: `localhost`, `127.0.0.1`은 개발 편의를 위해 HTTP라도 보안 컨텍스트로 친다. 그래서 로컬에선 되던 카메라가 배포하면 안 되는 일이 생긴다.

> 결론: "민감한 정보가 없는 사이트"라는 건 없다. 방문 기록 자체가 정보고, 변조는 사이트 내용과 무관하게 일어난다. MDN: "All websites should serve all their pages and subresources over HTTPS."

### 2. HTTPS를 켜려면 무엇이 필요한가

HTTPS = HTTP over TLS. TLS 서버가 되려면 결국 **세 가지**가 필요하다.

```
① 개인키 (private key)        ← 내 서버에서 만들고, 절대 밖으로 안 나간다
② 인증서 (certificate)        ← "이 공개키는 example.com의 것" + CA의 서명
③ TLS를 말할 수 있는 서버 설정  ← nginx/Caddy/로드밸런서/CDN 등에 ①②를 꽂는다
```

문제는 ②다. 자체 서명하면 만들 수야 있지만, 브라우저가 신뢰하는 **루트 CA**가 서명해 주지 않으면 사용자 브라우저가 경고를 띄운다(앞 노트의 `curl: (60)`이 그것). 그래서 **공인 CA에게 "내가 이 도메인의 주인이다"를 증명하고 서명을 받는 절차**가 필요하다.

### 3. 인증서를 받는 과정 — ACME (RFC 8555)

예전엔 CA 웹사이트에서 사람이 CSR을 붙여 넣고 메일로 확인하고 돈을 냈다. 2015년 Let's Encrypt가 등장해 이 과정을 **무료 + 완전 자동화**했고, 그 프로토콜이 ACME(Automatic Certificate Management Environment)다. RFC 8555의 목표는 서버가 "obtain certificates without user interaction"하는 것.

ACME가 발급하는 건 **DV(Domain Validation) 인증서**다. CA가 확인하는 유일한 것은 "요청자가 그 도메인을 실제로 통제하는가". 회사 실체를 확인하는 OV/EV는 자동화가 안 되므로 Let's Encrypt는 발급하지 않는다.

```mermaid
sequenceDiagram
    participant A as ACME 클라이언트 (certbot 등, 내 서버)
    participant CA as Let's Encrypt
    Note over A: 계정 키 쌍 생성 (첫 1회)
    A->>CA: newAccount (계정 공개키 등록)
    A->>CA: newOrder "example.com 인증서 주세요"
    CA-->>A: Authorization + Challenge 목록 (HTTP-01 / DNS-01 / TLS-ALPN-01)
    Note over A: 토큰을 웹서버 경로나 DNS TXT에 올려 둔다
    A->>CA: "준비됐어요, 확인하세요"
    CA->>A: 여러 네트워크 지점에서 토큰 확인 (도메인 통제 증명 완료)
    Note over A: 서버 키 쌍 생성 → CSR 작성, 서버키로 서명 + 계정키로 서명
    A->>CA: finalize (CSR)
    CA-->>A: 인증서 발급 + CT 로그에 기록
    Note over A: 60일쯤 뒤 같은 과정을 다시 → 자동 갱신
```

RFC 8555 §4가 말하는 네 단계: ① 주문(order) 제출 → ② 식별자(도메인) 통제 증명 → ③ CSR로 finalize → ④ 발급 대기 후 다운로드. 갱신은 "같은 과정을 반복"하는 것뿐이다.

**챌린지 3종** — "내가 이 도메인 주인이다"를 증명하는 방법 (Let's Encrypt 문서 기준):

| 챌린지 | 증명 방식 | 장점 | 단점 |
|---|---|---|---|
| **HTTP-01** (기본, 추천) | `http://도메인/.well-known/acme-challenge/<토큰>` 에 파일을 둔다. **포트 80만** 가능 | 자동화 쉬움, 보통 웹서버면 됨, 80→443 리다이렉트도 따라옴 | 와일드카드 불가, ISP가 80번 막으면 불가, 서버가 여러 대면 전부에 파일 필요 |
| **DNS-01** | `_acme-challenge.도메인` TXT 레코드에 값을 넣는다 | **와일드카드(`*.example.com`) 유일한 방법**, 비공개 서버도 가능 | DNS 제공자 API가 필요, 웹서버에 DNS API 키를 두는 위험 |
| **TLS-ALPN-01** | 443 포트의 TLS 핸드셰이크(ALPN) 안에서 응답 | 80번이 없어도 됨 | 클라이언트 지원 적음, "대형 호스팅용"이라고 문서가 명시 |

**유효기간과 갱신**: Let's Encrypt 기본 인증서는 **90일**, 60일마다 갱신 권장. 옵트인 단기 인증서는 6일. "짧게 만들어서 자동화를 강제"하는 설계다 — 사람이 손으로 갱신하면 반드시 까먹는다(만료 사고). 이 노트를 쓰면서 본 letsencrypt.org 자체 인증서도 11/3 → 2/1, 정확히 90일이었다.

**어디서 돌리나**: Let's Encrypt 시작 가이드의 첫 질문은 "호스팅 업체가 대신 해주나, 내가 ACME 클라이언트를 돌려야 하나"다.
- Vercel/Netlify/Cloudflare/GitHub Pages 같은 곳은 **플랫폼이 ACME 클라이언트를 대신 돌린다**. 도메인만 연결하면 끝.
- 내 VM에 nginx를 올렸다면 **certbot**(공식 추천) 또는 Caddy(ACME 내장, 설정 한 줄)를 쓴다. 테스트는 staging API로 먼저.

### 4. 서버 쪽에서 해야 할 것 — 체크리스트

인증서를 받았다고 끝이 아니다. "HTTPS가 켜진 사이트"가 되려면:

1. **TLS 설정은 Mozilla(현 TLSRef) Intermediate 프로필** — TLS 1.2 + 1.3만 허용(RFC 7525 최소선), 1.0/1.1은 끔. 일반 서버의 기본 추천. 1.3만 허용하는 Modern은 구형 클라이언트 지원이 필요 없을 때.
2. **HTTP → HTTPS 301 리다이렉트** — 80번 포트는 열어 두되(HTTP-01 때문에도), 모든 요청을 https로 보낸다. github.com도 `http://`로 가면 `301 Location: https://github.com/`.
3. **HSTS 헤더** — 리다이렉트만으론 첫 요청 한 번이 평문이라 그 순간 가로채기(SSL stripping)가 가능하다. HSTS는 브라우저에게 "앞으로 이 도메인은 https로만"을 기억시킨다.
   ```
   Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
   ```
   - 브라우저는 이 호스트를 HSTS 목록에 넣고, 다음부터 `http://` 입력을 **자체적으로** `https://`로 바꿔 요청한다. 인증서 오류가 나도 "무시하고 진행"을 **못 누른다**.
   - 평문 HTTP로 받은 HSTS 헤더는 무시된다(중간자가 조작할 수 있으니).
   - `preload`는 크롬이 관리하는 사전 목록에 넣어 "첫 방문" 공백까지 없앤다. 조건: `max-age ≥ 1년` + `includeSubDomains`. 되돌리기 어려우니 서브도메인 전부 HTTPS가 확실할 때만.
   - 실제: github.com은 `max-age=31536000; includeSubdomains; preload`, naver.com은 `max-age=63072000; includeSubdomains`.
4. **혼합 콘텐츠(mixed content) 제거** — HTTPS 페이지 안에서 `http://`로 이미지·스크립트를 부르면 브라우저가 업그레이드하거나 차단한다. 페이지 전체가 HTTPS여야 자물쇠가 뜬다.
5. **자동 갱신 확인** — certbot은 타이머를 설치하지만, `certbot renew --dry-run`으로 실제 되는지 보고, 만료 모니터링을 둔다.
6. **쿠키에 `Secure` 플래그** — 평문으로 쿠키가 나가지 않게.

### 5. 한 줄로 그리면

```
도메인 소유  →  ACME 클라이언트가 챌린지 통과  →  CA가 90일 인증서 발급
    →  웹서버에 키+인증서 꽂고 TLS 1.2/1.3만  →  80→443 리다이렉트 + HSTS
    →  60일마다 자동 갱신
```

## 핵심 요약
- HTTPS는 **도청·변조·위장**을 막는다. 사이트 내용이 민감하지 않아도 방문 기록은 정보이고, ISP/공용 Wi-Fi의 콘텐츠 주입은 어느 사이트에나 일어난다.
- 브라우저는 HTTPS만 **보안 컨텍스트**로 쳐서 카메라·위치·Service Worker·WebAuthn 등을 연다. `localhost`는 예외.
- HTTPS를 켜려면 **개인키 + CA가 서명한 인증서 + TLS 서버 설정** 세 가지. 개인키는 서버 밖으로 나가지 않는다.
- **ACME(RFC 8555)**: 계정 등록 → 주문 → 챌린지로 도메인 통제 증명 → CSR finalize → 발급. Let's Encrypt가 무료·자동으로 **DV 인증서**를 준다.
- 챌린지는 **HTTP-01**(포트 80, 기본), **DNS-01**(와일드카드 유일), **TLS-ALPN-01**(대형 호스팅용).
- 인증서는 **90일**, 60일마다 자동 갱신. 짧은 수명이 자동화를 강제한다.
- 서버 쪽 마무리: **TLS 1.2+만**(Intermediate 프로필), **80→443 301**, **HSTS**(preload는 1년+includeSubDomains), 혼합 콘텐츠 제거.

## 참고자료
- [web.dev — Why HTTPS matters](https://web.dev/articles/why-https-matters) — 무결성·프라이버시·신기능 접근 세 관점에서 HTTPS가 필요한 이유, ISP 광고 주입 사례
- [MDN — Transport Layer Security](https://developer.mozilla.org/en-US/docs/Web/Security/Transport_Layer_Security) — Encryption/Integrity/Authentication 정리, TLS 1.0/1.1 사용 금지, 혼합 콘텐츠
- [MDN — Secure contexts](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Secure_Contexts) — 보안 컨텍스트 정의와 [제한되는 기능 목록](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Secure_Contexts/features_restricted_to_secure_contexts)
- [MDN — Strict-Transport-Security](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security) — HSTS 문법, 디렉티브, 브라우저 동작, preload 조건
- [Let's Encrypt — How It Works](https://letsencrypt.org/how-it-works/) — 도메인 검증 → 발급 두 단계, 계정 키·CSR·CT 로그
- [Let's Encrypt — Getting Started](https://letsencrypt.org/getting-started/) — 호스팅이 해주나 vs 직접 certbot, staging API 권장
- [Let's Encrypt — Challenge Types](https://letsencrypt.org/docs/challenge-types/) — HTTP-01/DNS-01/TLS-ALPN-01 장단점
- [Let's Encrypt — FAQ](https://letsencrypt.org/docs/faq/) — 90일 수명, 60일 갱신 권장, 와일드카드는 DNS-01, OV/EV 미발급
- [RFC 8555 — ACME](https://datatracker.ietf.org/doc/html/rfc8555) — §4 Protocol Overview: account → order → authorization → challenge → finalize → certificate
- [TLSRef — Server Side TLS](https://docs.tlsref.org/server-side-tls.html) — (구 Mozilla SSL 가이드) Modern/Intermediate 프로필과 지원 클라이언트 표

## TODO 실습

> 실습 파일은 [lab/](lab/)에 있다. 모두 lab 폴더 안에서 실행한다. certbot/nginx 없이 openssl + python만으로 CA·웹서버 역할을 흉내 낸다.

- [ ] 평문 HTTP가 왜 위험한지 눈으로 보기 — 내가 "중간자"가 되어 본다
  - 실행 (터미널 2개):
    ```bash
    nc -l 8080                                              # 터미널 1: 서버인 척 듣기
    curl -s http://localhost:8080/login?user=jin&pw=1234    # 터미널 2 (끝나면 Ctrl+C)
    ```
    이어서 같은 걸 TLS로: 터미널 1 `nc -l 8443`, 터미널 2 `curl -sk https://localhost:8443/login?pw=1234`
  - 확인: 평문에서는 터미널 1에 `GET /login?user=jin&pw=1234`와 헤더가 **그대로 읽히고**, TLS에서는 깨진 바이트(ClientHello)만 보이면 성공. "HTTPS에서도 중간자가 알 수 있는 것"(어느 호스트·포트에 붙었는지)이 뭔지 한 줄로 적어 보기
- [ ] CA가 하는 일을 손으로 재현하기 — 사설 루트 CA로 서버 인증서 발급
  - 실행: `bash make_certs.sh` 후 `openssl x509 -in server.pem -noout -text | less`
  - 확인: 출력에 `issuer=CN=My Study Root CA`, `subject=CN=localhost`, SAN에 `DNS:localhost`, 그리고 `server.pem: OK`가 보이면 성공. 스크립트 ①②③이 각각 "브라우저 루트 저장소 / ACME 클라이언트 / CA" 중 누구 역할인지 말할 수 있으면 완료. `server.key`는 왜 ③에 안 쓰였는지도 생각해 보기
- [ ] HTTPS 서버 띄우고 신뢰 체인·리다이렉트·HSTS 확인하기
  - 실행 (터미널 1 `python3 https_server.py`, 터미널 2):
    ```bash
    curl -sI http://localhost:8080/                          # ① 평문 → 301
    curl -s https://localhost:8443/ -o /dev/null; echo $?    # ② CA를 모름
    curl -sI --cacert ca.pem https://localhost:8443/         # ③ CA를 신뢰
    curl -sIL --cacert ca.pem http://localhost:8080/         # ④ 리다이렉트 따라가기
    ```
  - 확인: ①에 `301 Moved Permanently`, ②는 종료코드 `60`, ③에 `Strict-Transport-Security: max-age=31536000; includeSubDomains`, ④에 301 다음 200이 이어지면 성공. `--cacert ca.pem`이 실제 브라우저에서는 무엇에 해당하는지 한 줄로 설명하기
- [ ] HTTP-01 챌린지 모의 — CA가 토큰을 가져가는 경로 확인
  - 실행 (서버 띄운 채): `curl -s http://localhost:8080/.well-known/acme-challenge/token-from-ca`
    그리고 `lab/.well-known/acme-challenge/`에 **새 토큰 파일을 하나 만들어** 같은 방식으로 받아 보기
  - 확인: 파일 내용이 **평문 HTTP(8080)**로 그대로 나오고, 다른 경로(`/anything`)는 301로 가면 성공. `https_server.py`에서 이 경로만 리다이렉트에서 빼 둔 줄을 찾고, 실제 Let's Encrypt가 이 요청을 **포트 80**으로만 보내는 이유를 설명하기
- [ ] TLS 1.2 미만 차단 확인 (Intermediate 프로필)
  - 실행 (서버 띄운 채): `curl -s --tls-max 1.1 --cacert ca.pem https://localhost:8443/ -o /dev/null; echo $?` 그리고 `curl -s --tlsv1.2 --tls-max 1.2 --cacert ca.pem https://localhost:8443/ -o /dev/null; echo $?`
  - 확인: 1.1은 종료코드 `35`, 1.2는 `0`이면 성공. `https_server.py`의 `minimum_version` 줄을 `TLSv1_3`으로 바꾸면(Modern 프로필) 1.2 요청도 실패하는지 보고 되돌리기
- [ ] 실제 사이트의 HTTPS 적용 상태 읽기
  - 실행:
    ```bash
    curl -sI http://github.com/ | grep -E 'HTTP/|Location'
    for h in github.com letsencrypt.org naver.com; do echo "## $h"; curl -sI https://$h/ | grep -i strict; done
    echo | openssl s_client -connect letsencrypt.org:443 -servername letsencrypt.org 2>/dev/null | openssl x509 -noout -issuer -dates
    ```
  - 확인: github가 `301 → https://`, 세 사이트 모두 HSTS 헤더가 보이고, letsencrypt.org 인증서가 `O=Let's Encrypt` 발급에 `notBefore`~`notAfter`가 **90일** 차이면 성공. 세 사이트 HSTS 값의 차이(`preload` 유무, max-age)를 비교해 적기

## 질문과 답

공부하면서 생긴 질문은 [QnA.md](QnA.md)에 정리해요.
