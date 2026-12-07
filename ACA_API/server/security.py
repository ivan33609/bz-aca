import os, time, base64
from Crypto.PublicKey import ECC
from Crypto.Signature import DSS
from Crypto.Hash import SHA256

# --- Key helpers ---
def generate_keypair():
    key = ECC.generate(curve='P-256')
    return key, key.public_key()

def export_pem(key):
    return key.export_key(format='PEM')

def sign_message(private_key, message: str) -> str:
    h = SHA256.new(message.encode())
    signer = DSS.new(private_key, 'fips-186-3')
    sig = signer.sign(h)
    return base64.b64encode(sig).decode()

def verify_signature(public_key_pem: str, message: str, signature_b64: str) -> bool:
    try:
        pub_key = ECC.import_key(public_key_pem)
        h = SHA256.new(message.encode())
        verifier = DSS.new(pub_key, 'fips-186-3')
        verifier.verify(h, base64.b64decode(signature_b64))
        return True
    except Exception:
        return False

def validate_timestamp(ts: float, window_s: float = 5.0) -> bool:
    return abs(time.time() - ts) < window_s
