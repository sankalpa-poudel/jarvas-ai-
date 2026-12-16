import json
import requests
from app.core.config import AGENT_API_URL, AGENT_API_KEY, AGENT_API_MODE

class StreamingAgent:
    """Generic adapter for an SSE or JSON agent endpoint.

    Expected request JSON: {"task": "..."}
    SSE events may contain {"text":"..."} or {"delta":"..."}.
    A final normal JSON response may contain {"output":"..."} or {"result":"..."}.
    Adapt this small class to the exact schema of your agent provider.
    """
    def run(self, task, on_chunk=None, on_status=None):
        if not AGENT_API_URL:
            raise RuntimeError("Agent API URL is not configured in .env.")
        headers = {"Content-Type": "application/json", "Accept": "text/event-stream, application/json"}
        if AGENT_API_KEY:
            headers["Authorization"] = f"Bearer {AGENT_API_KEY}"
        if on_status:
            on_status("Connecting to agent...")
        with requests.post(
            AGENT_API_URL,
            json={"task": task},
            headers=headers,
            stream=(AGENT_API_MODE == "sse"),
            timeout=(15, 300),
        ) as response:
            response.raise_for_status()
            content_type = response.headers.get("content-type", "").lower()
            if "text/event-stream" in content_type or AGENT_API_MODE == "sse":
                collected = []
                for raw in response.iter_lines(decode_unicode=True):
                    if not raw:
                        continue
                    line = raw.strip()
                    if line.startswith(":") or line.startswith("event:") or line.startswith("id:"):
                        continue
                    if line.startswith("data:"):
                        line = line[5:].strip()
                    if line == "[DONE]":
                        break
                    try:
                        payload = json.loads(line)
                        piece = payload.get("text") or payload.get("delta") or payload.get("output") or ""
                        status = payload.get("status")
                        if status and on_status:
                            on_status(str(status))
                    except json.JSONDecodeError:
                        piece = line
                    if piece:
                        collected.append(str(piece))
                        if on_chunk:
                            on_chunk(str(piece))
                return "".join(collected).strip()
            payload = response.json()
            result = payload.get("output") or payload.get("result") or payload.get("message") or json.dumps(payload, ensure_ascii=False)
            if on_chunk:
                on_chunk(str(result))
            return str(result)
