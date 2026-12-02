#!/usr/bin/env bash
set +x
set -euo pipefail
umask 077

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if [[ ${1:-} == --ask-pass ]]; then
    read -r -s -p "Password for the encrypted key: " CSCN_OPENSSL_DEMO_PASSPHRASE
    printf '\n'
    if [[ -z "$CSCN_OPENSSL_DEMO_PASSPHRASE" ]]; then
        printf 'The password cannot be empty.\n' >&2
        exit 1
    fi
    shift
else
    CSCN_OPENSSL_DEMO_PASSPHRASE=$(openssl rand -hex 24)
fi
export CSCN_OPENSSL_DEMO_PASSPHRASE

output=${1:-result}
mkdir -- "$output"
mkdir -- "$output/private"

run() {
    printf '$'
    printf ' %q' "$@"
    printf '\n'
    "$@"
}

run openssl version
printf '\n1. RSA key without password\n'
run openssl genpkey -quiet -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out "$output/private/key.pem"
run openssl pkey -in "$output/private/key.pem" -pubout -out "$output/public.pem"
run openssl dgst -sha256 -sign "$output/private/key.pem" -out "$output/message.sig" message.txt
run openssl dgst -sha256 -verify "$output/public.pem" -signature "$output/message.sig" message.txt

printf '\n2. Password-protected RSA key\n'
run openssl genpkey -quiet -algorithm RSA -pkeyopt rsa_keygen_bits:2048 \
    -aes-256-cbc -pass env:CSCN_OPENSSL_DEMO_PASSPHRASE -out "$output/private/key-protected.pem"
run head -n 1 "$output/private/key-protected.pem"
run openssl pkey -in "$output/private/key-protected.pem" \
    -passin env:CSCN_OPENSSL_DEMO_PASSPHRASE -pubout -out "$output/public-protected.pem"
run openssl dgst -sha256 -sign "$output/private/key-protected.pem" \
    -passin env:CSCN_OPENSSL_DEMO_PASSPHRASE -out "$output/message-protected.sig" message.txt
unset CSCN_OPENSSL_DEMO_PASSPHRASE
run openssl dgst -sha256 -verify "$output/public-protected.pem" \
    -signature "$output/message-protected.sig" message.txt
