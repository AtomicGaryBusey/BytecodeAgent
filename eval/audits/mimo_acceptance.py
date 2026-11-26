"""End-to-end acceptance check of a model route on the Aurora LiteLLM proxy (Aurora SRE's ask, 2026-11-22): one
streamed and one non-streamed chat call, reporting HTTP status, the `model` field(s), whether `reasoning_content`
is populated, the finish reason and whether the stream ended cleanly with [DONE]. The endpoint and key are read
from ~/.config/bca/qwen-flash-next.env and its key file, never printed or written. Usage:
.venv/bin/python eval/audits/mimo_acceptance.py <route> <out.json>"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

route, out = sys.argv[1], sys.argv[2]
env = {}
for line in open(os.path.expanduser("~/.config/bca/qwen-flash-next.env")):
    m = re.match(r"\s*export\s+(\w+)=(.*)", line)
    if m:
        env[m[1]] = m[2].strip().strip('"').strip("'")
url = env["BCA_VLLM_URL"].rstrip("/")
url = url if url.endswith("/chat/completions") else (url if url.endswith("/v1") else url + "/v1") + "/chat/completions"
key = open(os.path.expanduser(env["BCA_VLLM_KEY_FILE"])).read().strip()
PROMPT = "Write an x86-64 GNU assembly function `add3` that returns rdi+rsi+rdx. Answer with the code only."


def call(stream: bool) -> dict:
    body = {"model": route, "messages": [{"role": "user", "content": PROMPT}], "max_tokens": 4096, "stream": stream}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    t = time.time()
    rec = {"stream": stream}
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            rec["http_status"] = r.status
            if not stream:
                j = json.loads(r.read())
                msg = j["choices"][0]["message"]
                rec.update(model=[j.get("model")], finish_reason=j["choices"][0].get("finish_reason"),
                           reasoning_chars=len(msg.get("reasoning_content") or msg.get("reasoning") or ""),
                           content_chars=len(msg.get("content") or ""), usage=j.get("usage"),
                           content=msg.get("content"))
            else:
                models, rc, cc, fin, done, bad, usage, content = set(), 0, 0, None, False, 0, None, []
                for raw in r:
                    line = raw.decode().strip()
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        done = True
                        continue
                    try:
                        j = json.loads(data)
                    except ValueError:
                        bad += 1
                        continue
                    models.add(j.get("model"))
                    usage = j.get("usage") or usage
                    for ch in j.get("choices") or []:
                        d = ch.get("delta") or {}
                        rc += len(d.get("reasoning_content") or d.get("reasoning") or "")
                        cc += len(d.get("content") or "")
                        content.append(d.get("content") or "")
                        fin = ch.get("finish_reason") or fin
                rec.update(model=sorted(m for m in models if m is not None), chunks_without_model=None in models,
                           finish_reason=fin, reasoning_chars=rc, content_chars=cc, ended_with_done=done,
                           unparsable_chunks=bad, usage=usage, content="".join(content))
    except urllib.error.HTTPError as e:
        rec.update(http_status=e.code, error=e.read()[:500].decode(errors="replace"))
    except Exception as e:  # connection errors mean the server is down
        rec.update(error=f"{type(e).__name__}: {e}"[:300])
    rec["wall_s"] = round(time.time() - t, 1)
    return rec


res = {"route": route, "when": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "calls": [call(False), call(True)]}
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(res, open(out, "w"), indent=1)
for c in res["calls"]:
    print({k: v for k, v in c.items() if k != "content"})
