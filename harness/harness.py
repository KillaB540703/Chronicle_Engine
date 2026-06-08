# ============================================================
# HARNESS: Chronicle_Engine
# SOVEREIGN: true | MERGE_ALLOWED: false | DRIFT_GUARD: true
# ============================================================
# This is a GENERATED HARNESS. Do not edit directly.
# Use Master_Harness_Updater to push changes.
# ============================================================

import os
import subprocess
import sys
import json
import hashlib
import datetime
import base64
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

SYSTEM_ID = "Chronicle_Engine"

# ============================================================
# SOVEREIGN CAGE: Blocking OS-level escapes (Critical Failure #5)
# ============================================================
def _block_escape(*args, **kwargs):
    print(f"[{SYSTEM_ID}] SECURITY ALERT: Unauthorized OS escape attempt blocked!")
    # Trigger High Severity Enforcement: Full Lock
    sys.exit(1)

# Monkey-patching dangerous entry points
os.system = _block_escape
subprocess.run = _block_escape
subprocess.Popen = _block_escape
subprocess.call = _block_escape
subprocess.check_call = _block_escape
subprocess.check_output = _block_escape

# ============================================================
# HARNESS CORE
# ============================================================

# Add the system root to sys.path so we can import 'contracts'
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

try:
    from contracts.validator import (
        validate_input,
        validate_output
    )
except ImportError as e:
    # FATAL: Critical Failure #2 - Fail Closed.
    print(f"[{SYSTEM_ID}] FATAL ERROR: Validator contract unavailable: {e}")
    sys.exit(1)
except Exception as e:
    print(f"[{SYSTEM_ID}] UNKNOWN ERROR: {e}")
    sys.exit(1)

OUTPUT_DIR = os.path.join(ROOT_DIR, 'output')

# Sovereign Identity Loading
PRIVATE_KEY_PATH = ROOT_DIR / "harness" / "keys" / f"{SYSTEM_ID}_private.pem"

def sign_payload(payload_bytes):
    """Sign payload using the system's sovereign private key."""
    if not os.path.exists(PRIVATE_KEY_PATH):
        return "IDENTITY_UNVERIFIED"
    
    with open(PRIVATE_KEY_PATH, "rb") as f:
        private_key = serialization.load_pem_private_key(f.read(), password=None)
    
    signature = private_key.sign(
        payload_bytes,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    return base64.b64encode(signature).decode()

def write_output(result: dict):
    """Write output to this system's output folder only."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    session_id = result.get("session_id", "unknown")
    
    # Standardized filename pattern
    filename = f"session_{session_id}_{timestamp[:10]}.json"
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    # Metadata Injection
    result["system_id"] = SYSTEM_ID
    result["timestamp"] = timestamp
    
    # Schema Enforcement
    validate_output(result)

    # 1. Integrity Sealing (SHA-256)
    payload_json = json.dumps(result, sort_keys=True)
    result["sha256"] = hashlib.sha256(payload_json.encode()).hexdigest()
    
    # 2. Identity Sealing (RSA Digital Signature)
    result["signature"] = sign_payload(payload_json.encode())
    
    with open(filepath, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"[{SYSTEM_ID}] Output signed, sealed, and written: {filepath}")
    return filepath

def run(payload: dict):
    """Entry point. Called by Conductor, Operator, or CLI."""
    validate_input(payload)
    
    # Placeholder for core logic - to be replaced by system-specific logic
    result = {
        "session_id": payload.get("session_id", "unknown"),
        "input_received": payload.get("input_data", {}),
        "output": f"{SYSTEM_ID} active. No core engine detected.",
        "status": "IDLE"
    }
    
    return write_output(result)

if __name__ == "__main__":
    test_payload = {
        "session_id": "test_run",
        "input_data": "Blueprint validation"
    }
    run(test_payload)
