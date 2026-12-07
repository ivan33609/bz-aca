from pydantic import BaseModel, Field
from typing import Optional

class HandshakeRequest(BaseModel):
    client_id: str
    public_key: str
    timestamp: int
    signature: Optional[str] = None

class HandshakeResponse(BaseModel):
    server_id: str
    session_token: str
    signature: str
    timestamp: int  # <-- add this

class TelemetryPacket(BaseModel):
    client_id: str
    session_token: str
    coherence: float = Field(..., ge=0.0, le=1.0)
    power_w: float
    temp_c: float
    pairs_s: float
    util_gpu: float
    util_mem: float
    timestamp: int  # we’ll keep accepting it, but won’t trust it for PUF verify
    signature: Optional[str] = None
