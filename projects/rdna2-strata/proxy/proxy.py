import json, httpx, tiktoken, uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.responses import StreamingResponse

app = FastAPI(title="Strata Context Truncation Proxy")
STRATA_URL = "http://127.0.0.1:8080"
MAX_ALLOWED_TOKENS = 13000
SYSTEM_PROMPT = (
    "[SYSTEM INSTRUCTION: Answer directly WITHOUT generating <thought> blocks or internal reasoning. "
    "Respond in the user's language (Russian by default) with accurate technical terminology.]"
)

try:
    tokenizer = tiktoken.get_encoding("cl100k_base")
except Exception:
    tokenizer = None

def count_tokens(text: str) -> int:
    if not text: return 0
    return len(tokenizer.encode(text)) if tokenizer else len(text) // 3

def trim_messages(messages: list) -> list:
    sys_msg = {"role": "system", "content": SYSTEM_PROMPT}
    dialog = [m for m in messages if m.get("role") != "system"]
    kept, total = [], count_tokens(SYSTEM_PROMPT)
    for msg in reversed(dialog):
        c = msg.get("content", "")
        txt = " ".join(i.get("text", "") for i in c if isinstance(i, dict)) if isinstance(c, list) else str(c)
        t = count_tokens(txt)
        if total + t > MAX_ALLOWED_TOKENS and kept: break
        kept.append(msg)
        total += t
    kept.reverse()
    return [sys_msg] + kept

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
async def proxy_request(request: Request, path: str):
    url = f"{STRATA_URL}/{path}" + (f"?{request.query_params}" if request.query_params else "")
    headers = {k: v for k, v in request.headers.items() if k.lower() not in ("host", "content-length")}
    body = await request.body()
    is_stream = False
    if request.method == "POST" and body:
        try:
            data = json.loads(body.decode("utf-8"))
            if isinstance(data, dict):
                data.pop("model", None)
                is_stream = bool(data.get("stream", False))
                if isinstance(data.get("messages"), list):
                    data["messages"] = trim_messages(data["messages"])
                body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        except Exception:
            pass

    if is_stream:
        client = httpx.AsyncClient(timeout=None)
        up = await client.send(client.build_request(request.method, url, headers=headers, content=body), stream=True)
        async def gen():
            try:
                async for chunk in up.aiter_bytes(): yield chunk
            finally:
                await up.aclose(); await client.aclose()
        rh = {k: v for k, v in up.headers.items() if k.lower() not in ("content-length", "content-encoding")}
        return StreamingResponse(gen(), status_code=up.status_code, headers=rh, media_type=up.headers.get("content-type", "text/event-stream"))

    async with httpx.AsyncClient(timeout=None) as client:
        up = await client.request(request.method, url, headers=headers, content=body)
        rh = {k: v for k, v in up.headers.items() if k.lower() not in ("content-length", "content-encoding")}
        return Response(content=up.content, status_code=up.status_code, headers=rh)

if __name__ == "__main__":
    uvicorn.run(app, host="http://127.0.0.1", port=8081)
