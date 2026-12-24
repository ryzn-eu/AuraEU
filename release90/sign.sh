#!/usr/bin/env bash
set -euo pipefail
: "${1:?Indica APK di prova}" "${2:?Indica percorso di uscita}"
[[ -f "$1" && ! -e "$2" ]] || exit 1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base=https://raw.githubusercontent.com/aosp-mirror/platform_build/master/target/product/security
curl -fsSL "$base/testkey.x509.pem" -o "$tmp/cert.pem"
curl -fsSL "$base/testkey.pk8" -o "$tmp/key.pk8"
expected=a40da80a59d170caa950cf15c18c454d47a39b26989d8b640ecd745ba71bf5dc
openssl x509 -in "$tmp/cert.pem" -outform DER | sha256sum | grep -q "^$expected "
signer=(apksigner)
if [[ -n "${APKSIGNER_CP:-}" ]]; then signer=(java -cp "$APKSIGNER_CP" com.android.apksigner.ApkSignerTool); fi
"${signer[@]}" sign --key "$tmp/key.pk8" --cert "$tmp/cert.pem" --v4-signing-enabled false --out "$tmp/test.apk" "$1"
"${signer[@]}" verify --verbose --print-certs "$tmp/test.apk" > "$tmp/report"
grep -Fx "Signer #1 certificate SHA-256 digest: $expected" "$tmp/report"
mv -n "$tmp/test.apk" "$2"
