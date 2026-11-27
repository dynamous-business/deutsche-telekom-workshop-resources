#!/usr/bin/env bash
# seed_shelly.sh - seed a local ACME CSE with the Shelly Plug S resource tree from the spec
# (spec §1, §2.1-2.2 and one content instance per container, as the IPE would write it).
# Lets the dashboard tile (FR-7 to FR-9) be built and checked with no plug and no broker.
#
#   CSE=http://127.0.0.1:8080/cse-in ./seed_shelly.sh [power] [energy] [state]
set -euo pipefail
CSE=${CSE:-http://127.0.0.1:8080/cse-in}
POWER=${1:-12.34}; ENERGY=${2:-89329.211}; STATE=${3:-true}
H=(-H "X-M2M-RVI: 4" -H "Accept: application/json")
rid() { echo "seed-$RANDOM$RANDOM"; }

ae=$(curl -s -X POST "$CSE" "${H[@]}" -H "X-M2M-Origin: C" -H "X-M2M-RI: $(rid)" \
  -H "Content-Type: application/json;ty=2" \
  -d '{"m2m:ae":{"rn":"CShelly","api":"Nshelly.plugs.local","rr":false,"srv":["4"]}}')
aei=$(printf '%s' "$ae" | python -c 'import sys,json; print(json.load(sys.stdin).get("m2m:ae",{}).get("aei",""))' 2>/dev/null || true)
if [ -z "$aei" ]; then   # 4105: already exists. Recover the aei as CAdmin, not as origin C (spec §2.1 says C,
  # but the default ACME image answers C with 403/4103; the pipeline's experiment step found this on 25 Nov).
  aei=$(curl -s "$CSE/CShelly" "${H[@]}" -H "X-M2M-Origin: CAdmin" -H "X-M2M-RI: $(rid)" \
    | python -c 'import sys,json; print(json.load(sys.stdin)["m2m:ae"]["aei"])')
fi
echo "AE CShelly, aei=$aei"

mk_cnt() { curl -s -o /dev/null -w "container $1: %{http_code}\n" -X POST "$CSE/CShelly" "${H[@]}" \
  -H "X-M2M-Origin: $aei" -H "X-M2M-RI: $(rid)" -H "Content-Type: application/json;ty=3" \
  -d "{\"m2m:cnt\":{\"rn\":\"$1\",\"mni\":$2,\"mbs\":$3${4:+,\"mia\":$4}}}"; }
mk_cnt power 10 1000 3600; mk_cnt energy 10 1000 86400
# NOT the spec's "mia": 0 for state. Checked against ACME 2026.05.3 on 25 Nov: mia 0 gives every content
# instance an expiration time equal to its creation time, so /la is empty almost at once and the state
# tile would always show a placeholder. The spec (section 1) says mia 0 means "never ages out"; it doesn't.
# Leaving mia out keeps the CSE's default expiry. This is finding 14 of the spec stress test.
mk_cnt state 2 100

mk_cin() { curl -s -o /dev/null -w "latest $1 = $2: %{http_code}\n" -X POST "$CSE/CShelly/$1" "${H[@]}" \
  -H "X-M2M-Origin: $aei" -H "X-M2M-RI: $(rid)" -H "Content-Type: application/json;ty=4" \
  -d "{\"m2m:cin\":{\"cnf\":\"text/plain:0\",\"con\":\"$2\"}}"; }
mk_cin power "$POWER"; mk_cin energy "$ENERGY"; mk_cin state "$STATE"
