
import os
import time
import hmac
import hashlib
import base64
import secrets
import json
from datetime import datetime

def derive_puf_key(device_id: str, coherence: float, phase_offset: float = 0.0) -> str:
    """
    Derives a reproducible PUF-like key from device identity, coherence, and phase.
    The combination of coherence and phase acts as a physical fingerprint anchor.
    """
    seed = f"{device_id}:{coherence:.6f}:{phase_offset:.6f}"
    key = hashlib.sha256(seed.encode()).hexdigest()
    return key


def generate_session_token(device_id: str, coherence: float, phase_offset: float = 0.0, ts: int | None = None):
    """
    Combines PUF key + timestamp into a unique, verifiable session token.
    Returns (token_hex, timestamp_used).
    """
    if ts is None:
        ts = int(time.time())
    puf_key = derive_puf_key(device_id, coherence, phase_offset)
    raw_token = f"{device_id}:{puf_key}:{ts}"
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    return token_hash, ts


def verify_puf_integrity(device_id: str, coherence: float, phase_offset: float,
                         expected_token: str, ts: int, skew: int = 0):
    """
    Recomputes the expected token using the provided timestamp.
    Optional 'skew' allows checking a small ±window of seconds if needed.
    """
    # exact match
    computed, _ = generate_session_token(device_id, coherence, phase_offset, ts=ts)
    if hmac.compare_digest(computed, expected_token):
        return True

    # small tolerance if requested
    for dt in range(1, max(1, skew) + 1):
        for cand_ts in (ts - dt, ts + dt):
            c, _ = generate_session_token(device_id, coherence, phase_offset, ts=cand_ts)
            if hmac.compare_digest(c, expected_token):
                return True
    return False


def log_puf_event(
    device_id: str,
    coherence: float,
    phase_offset: float,
    result: bool,
    path: str = "puf_audit.log",
    ts: int | None = None,
    kind: str | None = None,           # "handshake" | "telemetry"
    session_token: str | None = None,  # correlate events per session
):
    if ts is None:
        ts = int(time.time())
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "device_id": device_id,
        "coherence": coherence,
        "phase_offset": phase_offset,
        "verified": result,
        "token_ts": ts,
        "kind": kind,
        "session_token": session_token,
    }
    with open(path, "a") as f:
        f.write(json.dumps(entry) + "\n")
