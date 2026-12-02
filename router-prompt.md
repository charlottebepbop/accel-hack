Build a small router service in Python. Work only inside `~/Documents/accel-hack/router/` (create it). Use the existing venv at `~/Documents/accel-hack/.venv` (Python 3.14). Install packages with `uv pip install --python ~/Documents/accel-hack/.venv/bin/python fastapi uvicorn anthropic` (`openai` is already installed). Keys load from `~/Documents/accel-hack/.env`: `NEBIUS_API_KEY` and `ANTHROPIC_API_KEY`. Never print them or write them to any file or log.

## What it does
An OpenAI-compatible endpoint. Employees point their existing tools at it with a custom base URL. Every request first goes through a gate. Sensitive requests are answered by an open model on Nebius in the EU. The rest go to Claude.

## Files
- `gate.py`: I write this myself. Do NOT create, edit or overwrite it. Its interface:
  `gate(text: str) -> dict` returns `{"label": "sensitive" | "ok", "prompt_tokens": int, "completion_tokens": int}`. It fails closed: on errors it returns `"sensitive"`.
- `fake_gate.py`: yours. Same interface. Returns `"sensitive"` if the text contains the word `Patient` or `Bewohner`, otherwise `"ok"`, with 0 tokens. Used when the env var `GATE=fake` is set, so you can test before my gate exists.
- `app.py`: the FastAPI app.
- `log.db`: SQLite, created on startup.

## Endpoint: `POST /v1/chat/completions`
- Accept the OpenAI chat request body. Ignore the `model` field from the client.
- Gate input: all `user` message contents in the request, joined with newlines. Not just the last message, because earlier turns can hold sensitive data.
- `sensitive` → call Nebius with the OpenAI client: `base_url="https://api.tokenfactory.nebius.com/v1/"`, model `openai/gpt-oss-120b`, pass the client's messages through unchanged.
- `ok` → call Claude with the `anthropic` SDK, model `claude-sonnet-5-5`. Convert OpenAI messages to Anthropic format (system messages go to the `system` parameter).
- Return a normal OpenAI `chat.completion` JSON response. Set its `model` field to the model that actually answered. Add the response header `X-Route: sensitive|ok`.
- If the client sends `stream: true`, return a valid SSE stream that contains the full answer as one chunk, then `data: [DONE]`. No real token streaming.
- If the answering model fails, return HTTP 502 with an OpenAI-style error. Still write the log row, with `error` set.
- Also serve `GET /v1/models` with one entry, `router`, so tools that list models don't break.

## Log: one row per request in `log.db`, table `requests`
Columns: `id` (uuid), `ts` (UTC ISO), `category` (sensitive/ok), `answer_model`, `gate_ms`, `total_ms`, `gate_prompt_tokens`, `gate_completion_tokens`, `answer_prompt_tokens`, `answer_completion_tokens`, `cost_usd`, `error` (null or short text).
**Never store prompt or answer text.** The log is for a compliance reader. It shows that a sensitive request stayed in the EU, not what it said.

Cost: put prices per million tokens as constants at the top of `app.py`. gpt-oss-120b on Nebius: input $0.15, output $0.60. Claude: leave `None` with a `TODO: fill from Anthropic pricing page` comment, and write cost as null for Claude rows until it's filled. Do not guess the Claude price. `cost_usd` = gate cost + answer cost.

## `GET /log`
One plain HTML page. A table of the last 50 rows, newest first. Columns: time (Europe/Berlin, HH:MM:SS), category, answer model, total ms, cost. Sensitive rows get a light amber background. Above the table: count of requests, count sensitive, total cost. Refresh every 2 seconds with `<meta http-equiv="refresh">`. No JS framework, no build step.

## Run
`cd ~/Documents/accel-hack/router && ../.venv/bin/uvicorn app:app --port 8000`

## Done when (test with `GATE=fake`, show me the output)
1. `curl` a harmless request → answered by Claude, header `X-Route: ok`.
2. `curl` a request containing `Patient` → answered by gpt-oss, header `X-Route: sensitive`.
3. `sqlite3 log.db "select * from requests"` shows 2 rows, no prompt text in any column.
4. `/log` shows both rows.
5. The same request with `stream: true` returns valid SSE.

Keep it to one `app.py` under ~250 lines. No auth, no Docker, no tests framework. Ask me before adding anything not listed here.
