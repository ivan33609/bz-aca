from fastapi import FastAPI, HTTPException, Query
from .audit import tail_puf_log
from typing import Dict
import time

from .models import HandshakeRequest, TelemetryPacket, HandshakeResponse
from .security_puf import generate_session_token, verify_puf_integrity, log_puf_event

app = FastAPI(title="ACA Quantum-Resilient API", version="0.4")

SERVER_ID = "ACA-SRV-" + str(int(time.time()))
SESSIONS: Dict[str, Dict] = {}

@app.get("/")
def root():
    return {"status": "ACA API online", "server_id": SERVER_ID}

@app.post("/v1/handshake", response_model=HandshakeResponse)
def handshake(req: HandshakeRequest):
    # TODO: replace with real local coherence/phase
    C = 0.9480
    phi = -0.89

    token, ts = generate_session_token(req.client_id, C, phi)

    # store session (bind client_id + ts + phi)
    SESSIONS[token] = {
        "client_id": req.client_id,
        "ts": ts,
        "phi": phi,
        "created_at": int(time.time()),
    }

    log_puf_event(req.client_id, C, phi, True, ts=ts, kind="handshake", session_token=token)

    return HandshakeResponse(
        server_id=SERVER_ID,
        session_token=token,
        signature="puf-attested",
        timestamp=ts,           # <-- return ts to client
    )

@app.post("/v1/telemetry")
def telemetry(pkt: TelemetryPacket):
    sess = SESSIONS.get(pkt.session_token)
    if not sess:
        raise HTTPException(status_code=401, detail="unknown session token")
    if sess["client_id"] != pkt.client_id:
        raise HTTPException(status_code=401, detail="client_id mismatch for session")

    # Use the stored handshake ts and phi — do NOT trust client ts for PUF verify
    stored_ts = sess["ts"]
    phi = sess["phi"]

    C = pkt.coherence
    ok = verify_puf_integrity(pkt.client_id, C, phi, pkt.session_token, stored_ts, skew=3)
    log_puf_event(pkt.client_id, C, phi, ok, ts=stored_ts, kind="telemetry", session_token=pkt.session_token)
    if not ok:
        raise HTTPException(status_code=401, detail="PUF attestation failed")
    # Policy bands – adjust to your profile as needed
    if not (0.94 <= pkt.coherence <= 1.00):
        raise HTTPException(status_code=422, detail=f"coherence {pkt.coherence:.4f} out of policy")
    if pkt.power_w > 220:
        raise HTTPException(status_code=422, detail=f"power {pkt.power_w:.1f}W exceeds policy")
    if pkt.temp_c > 95:
        raise HTTPException(status_code=422, detail=f"temp {pkt.temp_c:.1f}C exceeds policy")

    # (Optional) add policy checks here (power/temp/throughput bands)
    return {"ok": True, "msg": "telemetry verified via PUF"}

@app.get("/v1/puf/status")
def puf_status(limit: int = Query(20, ge=1, le=200)):
    rows = tail_puf_log(limit)
    # return parsed JSON lines when possible; otherwise raw string
    parsed = []
    for line in rows:
        try:
            import json
            parsed.append(json.loads(line))
        except Exception:
            parsed.append({"raw": line})
    return {"count": len(parsed), "entries": parsed}
