#!/usr/bin/env bash
set -e

API="http://127.0.0.1:8000"
CLIENT_ID="node-01"
COH_GOOD="0.9480"   # use the same C for valid and policy tests
PHI_NOTE="-0.89"    # informational only (server stores phi internally)

echo "[1] Handshake (PUF-attested)…"
HS_JSON=$(curl -s -X POST "$API/v1/handshake" \
  -H "Content-Type: application/json" \
  -d "{\"client_id\":\"$CLIENT_ID\",\"public_key\":\"dummy\",\"timestamp\":$(date +%s)}")

TOKEN=$(echo "$HS_JSON" | python3 -c 'import sys,json; print(json.load(sys.stdin)["session_token"])')
TS=$(echo "$HS_JSON" | python3 -c 'import sys,json; print(json.load(sys.stdin)["timestamp"])')

echo "   → TOKEN=$TOKEN"
echo "   → TS=$TS"
echo

echo "[2] Telemetry (valid: PUF OK + policy OK)…"
curl -s -X POST "$API/v1/telemetry" \
  -H "Content-Type: application/json" \
  -d "{\"client_id\":\"$CLIENT_ID\",\"session_token\":\"$TOKEN\",\"coherence\":$COH_GOOD,\
       \"power_w\":170.0,\"temp_c\":58.0,\"pairs_s\":134.0,\
       \"util_gpu\":99.0,\"util_mem\":100.0,\"timestamp\":$TS}" | python3 -m json.tool
echo

echo "[3] Telemetry (tamper with coherence → expect PUF 401)…"
curl -s -X POST "$API/v1/telemetry" \
  -H "Content-Type: application/json" \
  -d "{\"client_id\":\"$CLIENT_ID\",\"session_token\":\"$TOKEN\",\"coherence\":0.8500,\
       \"power_w\":170.0,\"temp_c\":58.0,\"pairs_s\":134.0,\
       \"util_gpu\":99.0,\"util_mem\":100.0,\"timestamp\":$TS}" | python3 -m json.tool || true
echo "   (Changing C breaks the PUF recomputation → token mismatch → 401)"
echo

echo "[4] Telemetry (same coherence, but power > 220 → expect policy 422)…"
curl -s -X POST "$API/v1/telemetry" \
  -H "Content-Type: application/json" \
  -d "{\"client_id\":\"$CLIENT_ID\",\"session_token\":\"$TOKEN\",\"coherence\":$COH_GOOD,\
       \"power_w\":240.0,\"temp_c\":58.0,\"pairs_s\":134.0,\
       \"util_gpu\":99.0,\"util_mem\":100.0,\"timestamp\":$TS}" | python3 -m json.tool || true
echo "   (PUF passes because tuple is the same; policy fails due to power cap)"
echo

echo "[5] Latest PUF audit entries:"
curl -s "$API/v1/puf/status?limit=10" | python3 -m json.tool
