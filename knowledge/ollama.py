"""Bounded requests to a locally installed Ollama model. No redirects, proxies or model pulls."""
import http.client
import json
import re

from .common import HEX, Error, parse, require

OFFLINE = "Ollama is unavailable on 127.0.0.1:11434. Start Ollama or use keyword search."


def request(endpoint, payload=None, *, timeout=90, limit=4 << 20):
    conn = None
    try:
        conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=timeout)
        body = json.dumps(payload).encode() if payload is not None else None
        conn.request("POST" if body else "GET", endpoint, body, {"Content-Type": "application/json"})
        response = conn.getresponse()
        require(response.status == 200, "Ollama rejected the request. Check the local model and its context size.")
        raw = response.read(limit + 1)
        require(len(raw) <= limit, "Oversized Ollama response.")
        data = parse(raw)
        require(type(data) is dict and "error" not in data, "Invalid Ollama response.")
        return data
    except (OSError, http.client.HTTPException) as exc:
        raise Error(OFFLINE) from exc
    finally:
        if conn is not None:
            conn.close()


def name(value):
    require(type(value) is str and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._/-]{0,99}(:[a-zA-Z0-9._-]{1,64})?", value)
            and "cloud" not in value.lower() and ".." not in value and "//" not in value,
            "Choose an installed local model.")
    return value if ":" in value else value + ":latest"


def identity(model, capability):
    """Check metadata before sending a question, passage or simulated task."""
    models = request("/api/tags").get("models")
    require(type(models) is list, "Invalid Ollama model list.")
    found = [item for item in models if type(item) is dict and model in (item.get("name"), item.get("model"))]
    require(len(found) == 1, "Model not installed. Check ollama list and use its exact local name.")
    digest = found[0].get("digest")
    require(type(digest) is str and re.fullmatch(HEX, digest), "Missing local model digest.")
    info = request("/api/show", {"model": model})
    require(not any(item.get(k) for item in (found[0], info) for k in ("remote_host", "remote_model")),
            "Remote models are disabled.")
    caps = info.get("capabilities")
    require(type(caps) is list and capability in caps, f"Choose a local model with {capability} capability.")
    return digest
