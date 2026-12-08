import hashlib
import hmac
import json
from pathlib import Path


def _sign(data, key):
    payload = json.dumps(data, sort_keys=True).encode()
    return hmac.new(key.encode(), payload, hashlib.sha256).hexdigest()


def save(path, data, key):
    Path(path).write_text(json.dumps({"data": data, "hmac": _sign(data, key)}, indent=2))


def load(path, key):
    try:
        doc = json.loads(Path(path).read_text())
        data = doc["data"]
        valid = hmac.compare_digest(doc["hmac"], _sign(data, key))
    except (ValueError, KeyError, TypeError) as e:
        raise ValueError("Baseline is corrupted") from e
    if not valid:
        raise ValueError("Baseline signature mismatch: tampered file or wrong key")
    return data
