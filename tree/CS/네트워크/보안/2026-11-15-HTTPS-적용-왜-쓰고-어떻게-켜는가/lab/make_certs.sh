#!/usr/bin/env bash
# 실제 CA(Let's Encrypt 등)가 하는 일을 손으로 재현한다.
#   1) "내 CA"의 루트 키·인증서 만들기        → ca.key, ca.pem   (브라우저의 루트 CA 역할)
#   2) 서버 키 + CSR(인증서 서명 요청) 만들기   → server.key, server.csr  (ACME 클라이언트가 하는 일)
#   3) CA가 CSR에 서명해서 서버 인증서 발급     → server.pem       (CA가 하는 일)
# 사용법: bash make_certs.sh   (lab 폴더에서)
set -euo pipefail
cd "$(dirname "$0")"

echo "① 루트 CA 만들기"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
  -keyout ca.key -out ca.pem -days 30 \
  -subj "/CN=My Study Root CA" \
  -addext "basicConstraints=critical,CA:TRUE" \
  -addext "keyUsage=critical,keyCertSign,cRLSign"

echo "② 서버 키와 CSR 만들기 (개인키는 서버 밖으로 절대 나가지 않는다)"
openssl req -new -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
  -keyout server.key -out server.csr \
  -subj "/CN=localhost"

echo "③ CA가 CSR에 서명 → 서버 인증서 발급 (SAN은 CA가 검증한 도메인만 넣는다)"
cat > server.ext <<EXT
subjectAltName = DNS:localhost, IP:127.0.0.1
basicConstraints = CA:FALSE
keyUsage = critical, digitalSignature
extendedKeyUsage = serverAuth
EXT
openssl x509 -req -in server.csr -CA ca.pem -CAkey ca.key -CAcreateserial \
  -out server.pem -days 7 -extfile server.ext

echo
echo "발급된 인증서:"
openssl x509 -in server.pem -noout -subject -issuer -dates -ext subjectAltName
echo
echo "체인 검증 (CA를 신뢰한다고 가정):"
openssl verify -CAfile ca.pem server.pem
