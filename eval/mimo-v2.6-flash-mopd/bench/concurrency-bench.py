#!/usr/bin/env python3
"""Aggregate decode throughput vs concurrency for the model at $BENCH_URL, with peak
host memory on both Sparks sampled during each level (unified memory: `free` is what Ray's
95% OOM monitor sees).

usage: concurrency-bench.py <label> [levels, default 1,2,4,8] [max_tokens, default 1024]
Each level runs `level` simultaneous streams, each with a distinct ~6k-token prompt prefix
(defeats prefix caching, exercises prefill + KV), temperature 0, thinking off.
"""
import json, subprocess, sys, threading, time, urllib.request, concurrent.futures as cf

URL = __import__("os").environ.get("BENCH_URL", "http://127.0.0.1:8110/v1/chat/completions")  # the vLLM listener
MODEL = __import__("os").environ.get("MODEL", "gym-eval")   # served name to request
label = sys.argv[1]
levels = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1,2,4,8").split(",")]
max_tokens = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
FILLER = " ".join(f"line {i}: the quick brown fox jumps over the lazy dog." for i in range(500))

def one(i):
    prompt = (f"[request {i} / {time.time_ns()}]\n" + FILLER +
              "\n\nIgnore the text above. Write a detailed, well-commented C implementation of a "
              "hash map with open addressing, then explain its complexity.")
    body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens, "temperature": float(__import__("os").environ.get("TEMP", "0")), "stream": True,
            "stream_options": {"include_usage": True},
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    t0 = time.time(); first = None; out = 0; ptok = 0
    with urllib.request.urlopen(req, timeout=1800) as r:
        for line in r:
            if not line.startswith(b"data: ") or line.strip() == b"data: [DONE]":
                continue
            j = json.loads(line[6:])
            if j.get("choices") and first is None:
                first = time.time()
            if j.get("usage"):
                out = j["usage"]["completion_tokens"]; ptok = j["usage"]["prompt_tokens"]
    t1 = time.time()
    return {"ttft": first - t0, "decode_s": t1 - first, "out": out, "prompt": ptok, "wall": t1 - t0}

def used_gib(host):
    cmd = ["free", "-b"] if host is None else ["ssh", "-o", "BatchMode=yes", host, "free -b"]
    try:
        line = subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout.splitlines()[1].split()
        return (int(line[1]) - int(line[6])) / 2**30   # total - available
    except Exception:
        return float("nan")

for c in levels:
    peak = {"spark1": 0.0, "spark2": 0.0}; stop = threading.Event()
    def sampler():
        while not stop.is_set():
            peak["spark1"] = max(peak["spark1"], used_gib(None))
            if __import__("os").environ.get("WORKER_IP"):   # worker memory over ssh; skipped if unset
                peak["spark2"] = max(peak["spark2"], used_gib(__import__("os").environ["WORKER_IP"]))
            stop.wait(2)
    th = threading.Thread(target=sampler, daemon=True); th.start()
    t0 = time.time()
    with cf.ThreadPoolExecutor(c) as ex:
        res = list(ex.map(one, range(c)))
    wall = time.time() - t0; stop.set(); th.join()
    toks = sum(r["out"] for r in res)
    per = sum(r["out"] / r["decode_s"] for r in res) / c
    print(f"[{label}] c={c:<2} prompt~{res[0]['prompt']} tok  aggregate {toks / wall:6.1f} tok/s  "
          f"per-stream {per:5.1f} tok/s  ttft max {max(r['ttft'] for r in res):5.1f}s  "
          f"peak used: spark1 {peak['spark1']:.1f} GiB, spark2 {peak['spark2']:.1f} GiB", flush=True)
