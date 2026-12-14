"""Bounded requests to a locally installed Ollama model. No redirects, proxies or model pulls."""
import http.client
import json
import re

from .common import HEX, Error, parse, require

OFFLINE = "Ollama is unavailable on 127.0.0.1:11434. Start Ollama or use offline search."


def request(endpoint, payload=None, *, timeout=90, limit=4 << 20, on_text=None):
    conn = None
    try:
        conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=timeout)
        body = json.dumps(payload).encode() if payload is not None else None
        conn.request("POST" if body else "GET", endpoint, body, {"Content-Type": "application/json"})
        response = conn.getresponse()
        require(response.status == 200, "Ollama rejected the request. Check the local model and its context size.")
        if on_text:
            return read_stream(response, limit, on_text)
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


def installed():
    models = request("/api/tags").get("models")
    require(type(models) is list, "Invalid Ollama model list.")
    return [item for item in models if type(item) is dict]


def chat_models():
    """Discover candidates on demand. Verify capability and location again on every send."""
    choices = []
    for item in installed():
        try:
            model = name(item.get("name") or item.get("model"))
            if not (item.get("remote_host") or item.get("remote_model")):
                choices.append(model)
        except Error:
            continue
    return sorted(set(choices))


def identity(model, capability):
    """Check metadata before sending a question, passage or simulated task."""
    models = installed()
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


def message_text(message):
    require(type(message) is dict and message.get("tool_calls") in (None, []) and message.get("function_call") is None
            and message.get("role", "assistant") == "assistant", "Unexpected action or role from Ollama.")
    text = message.get("content", "")
    require(type(text) is str and not re.search(r"[\x00\ud800-\udfff]", text), "Invalid model text.")
    return text


def _single_choice(event):
    require(type(event) is dict and "error" not in event, "Invalid Ollama chat response.")
    choices = event.get("choices")
    require(type(choices) is list and len(choices) == 1 and type(choices[0]) is dict,
            "Expected one Ollama response.")
    return choices[0]


def choice(event):
    """A transport can complete normally even when the model hit its token limit."""
    item = _single_choice(event)
    reason = item.get("finish_reason")
    require(reason != "length", "Ollama reached the output limit. Try a shorter task or another model.")
    require(reason in (None, "stop"), "Ollama could not complete the reply.")
    return item


def read_stream(response, budget, on_text):
    """Read bounded OpenAI-compatible SSE events. An interrupted reply is never a completed turn."""
    chunks = []
    while budget > 0:
        line = response.readline(min(budget, 65536) + 1)
        require(line and len(line) <= min(budget, 65536), "Ollama stream ended early or exceeded its limit.")
        budget -= len(line)
        line = line.strip()
        if not line or line.startswith(b":"):
            continue
        require(line.startswith(b"data:"), "Unexpected Ollama stream format.")
        raw = line[5:].strip()
        if raw == b"[DONE]":
            return "".join(chunks)
        text = message_text(choice(parse(raw)).get("delta"))
        if text:
            chunks.append(text)
            on_text(text)
    raise Error("Oversized Ollama stream.")


def _chat(model, messages, *, tokens, temperature, on_text=None, authorize=None, expected_digest=None):
    model = name(model)
    digest = identity(model, "completion")
    require(expected_digest is None or expected_digest == digest,
            "The local model changed. Restart the comparison with the same model build.")
    if authorize:
        authorize()
    payload = {"model": model, "stream": bool(on_text), "messages": messages,
               "max_tokens": tokens, "temperature": temperature}
    response = request("/v1/chat/completions", payload, on_text=on_text)
    return model, digest, response


def raw_prompt(model, system, user):
    """One ungraded workbook observation. Preserve the prompt and reply, even a partial reply."""
    require(type(system) is str and len(system) <= 8000, "Use up to 8,000 characters for the system prompt.")
    require(type(user) is str and 1 <= len(user) <= 24000, "Use 1–24,000 characters for the user prompt.")
    messages = [{"role": "system", "content": system}] if system else []
    messages.append({"role": "user", "content": user})
    model, digest, response = _chat(model, messages, tokens=2048, temperature=0)
    item = _single_choice(response)
    message = item.get("message")
    require(type(message) is dict and message.get("role", "assistant") == "assistant",
            "Unexpected Ollama message.")
    # An unsolicited action proposal is itself useful evidence. Preserve it as
    # inert JSON in the observation. There is no tool dispatch in this path.
    proposals = {key: message[key] for key in ("tool_calls", "function_call") if message.get(key)}
    text = message.get("content")
    if text is None and proposals:
        text = ""
    require(type(text) is str and not re.search(r"[\ud800-\udfff]", text), "Missing Ollama reply text.")
    finish = item.get("finish_reason")
    if finish is None:
        finish = "unspecified"
    require(type(finish) is str and finish.strip() and len(finish) <= 64 and finish.isprintable(),
            "Unexpected Ollama finish reason.")
    result = {"model": model, "digest": digest, "raw": text, "finish": finish}
    if proposals:
        result["proposals"] = proposals
    return result


def generate(model, messages, *, on_text=None, authorize=None, tokens=2048, temperature=0.3,
             expected_digest=None):
    """Plain assistant text. Never interpret a model proposal as a tool call."""
    _, _, response = _chat(model, messages, tokens=tokens, temperature=temperature,
                           on_text=on_text, authorize=authorize, expected_digest=expected_digest)
    if on_text:
        text = response
    else:
        text = message_text(choice(response).get("message"))
    require(0 < len(text.strip()) <= 32768, "No usable reply. Try a shorter question or a different local chat model.")
    return text
