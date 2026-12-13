#!/bin/bash
set -euo pipefail
umask 077
mkdir -p resultados/red
cd resultados/red
if [[ ! -e servidor.key && ! -e servidor.crt ]]; then
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 365 -subj /CN=FamilyTV -addext "subjectAltName=IP:${TV_HOST:?}" -keyout servidor.key -out servidor.crt
fi
openssl x509 -in servidor.crt -checkend 86400 -noout
openssl x509 -in servidor.crt -checkip "$TV_HOST" -noout | grep 'does match'
