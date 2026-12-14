#!/usr/bin/env python3
"""Send one long request and, while it runs, short queries on a fixed schedule.

This is the test behind "Short queries during a long request" in the README.
It measures whether an OpenAI-compatible server can answer short queries
while it is still reading (prefilling) a very long prompt.

What it does:
  * Sends the long prompt from the fixture as one streaming chat request
    (thinking on, reasoning_effort "high", max_tokens 1024 by default).
  * Starting --first-offset seconds after the start, and then every
    --interval seconds until the long request finishes, sends a short
    question (thinking off, max_tokens 32 by default).
  * Also sends one extra short question as soon as the long request
    produces its first token.
  * For each short query, records the time to the first content token
    (TTFT) and whether it was sent while the long prompt was being read
    ("prefill"), while the long answer was being generated ("generation"),
    or after the long request finished ("after").
  * Checks whether the long answer contains the expected codes in order.

Fixture (JSON), made with scripts/make_ledger.py (its defaults give the
ledger used for the published results) or by hand:
  {
    "prompt": "<the long prompt, e.g. a ledger and a question>",
    "gold":   ["ABCD1234", "EFGH5678", "IJKL9012"],
    "sha256": "<optional; computed from prompt if missing>"
  }
"gold" lists the 8-character codes (A-Z, 0-9) the answer should contain,
in order. The answer is scanned for standalone 8-character codes and the
i-th code found is compared with gold[i].

Output (in --out-dir):
  requests.jsonl  one line per request as it finishes
  result.json     summary: long request, all short queries, gold check

Usage:
  python3 make_ledger.py --out ledger.json
  python3 mixed.py --base-url http://localhost:8080 --fixture ledger.json \
      --out-dir results/my-run

Connection settings can also come from the environment:
  MIXED_BASE_URL, MIXED_API_KEY, MIXED_MODEL

Notes:
  * The request body includes some non-standard fields (cache_prompt,
    cache_persist, reasoning_effort, chat_template_kwargs.enable_thinking)
    so that prompt caching stays off and thinking can be switched per
    request. Servers that do not know them usually ignore them; remove
    them in build_payload() if yours rejects them.
  * The server must be started with enough context for the long prompt
    and with at least two concurrent requests allowed.
  * Uses only the Python standard library.
"""
import argparse
import concurrent.futures as cf
import datetime
import hashlib
import json
import os
import re
import statistics
import threading
import time
import urllib.request
from pathlib import Path

# Fixed, harmless short questions, sent in turn on the schedule.
SHORT_PROMPTS = [
    "What is 7 plus 8?",
    "Name the capital of Japan.",
    "What color is a ripe lemon?",
    "How many sides does a triangle have?",
    "What is 9 times 3?",
    "Name a month with 28 days.",
    "What gas do plants absorb?",
    "What is the square root of 64?",
]
# Sent once, right after the long request produces its first token.
FIRST_TOKEN_PROMPT = "What is 6 times 7?"


def parse_args():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--base-url", default=os.environ.get("MIXED_BASE_URL"),
                   help="server root, e.g. http://localhost:8080 (/v1 is added); env MIXED_BASE_URL")
    p.add_argument("--api-key", default=os.environ.get("MIXED_API_KEY"),
                   help="sent as 'Authorization: Bearer ...' if set; env MIXED_API_KEY")
    p.add_argument("--model", default=os.environ.get("MIXED_MODEL"),
                   help="model id; default: the first one from /v1/models; env MIXED_MODEL")
    p.add_argument("--fixture", required=True, help="fixture JSON (see above)")
    p.add_argument("--out-dir", required=True, help="directory for requests.jsonl and result.json")
    p.add_argument("--first-offset", type=float, default=5.0,
                   help="seconds before the first scheduled short query (default 5)")
    p.add_argument("--interval", type=float, default=30.0,
                   help="seconds between scheduled short queries (default 30)")
    p.add_argument("--long-max-tokens", type=int, default=1024)
    p.add_argument("--short-max-tokens", type=int, default=32)
    p.add_argument("--timeout", type=float, default=7200.0,
                   help="per-request timeout in seconds (default 7200)")
    a = p.parse_args()
    if not a.base_url:
        p.error("--base-url or MIXED_BASE_URL is required")
    return a


def main():
    args = parse_args()
    dest = Path(args.out_dir)
    dest.mkdir(parents=True, exist_ok=True)
    url = args.base_url.rstrip("/") + "/v1"
    headers = {"Content-Type": "application/json"}
    if args.api_key:
        headers["Authorization"] = "Bearer " + args.api_key

    fixture = json.loads(Path(args.fixture).read_text(encoding="utf-8"))
    fixture_hash = fixture.get("sha256") or hashlib.sha256(fixture["prompt"].encode()).hexdigest()

    model = args.model
    if not model:
        req = urllib.request.Request(url + "/models", headers=headers)
        with urllib.request.urlopen(req, timeout=8) as r:
            model = json.load(r)["data"][0]["id"]

    clock = time.monotonic
    baseline = clock()
    long_first = threading.Event()  # the long request produced its first token
    long_done = threading.Event()   # the long request finished
    lock = threading.Lock()

    def stamp():
        return clock() - baseline

    def build_payload(prompt, long):
        return dict(
            model=model,
            messages=[dict(role="user", content=prompt)],
            max_tokens=args.long_max_tokens if long else args.short_max_tokens,
            temperature=0,
            stream=True,
            stream_options={"include_usage": True},
            cache_prompt=False,
            cache_persist=False,
            reasoning_effort="high" if long else "none",
            chat_template_kwargs={"enable_thinking": long},
        )

    def run_request(kind, idx, trigger, prompt):
        row = dict(kind=kind, index=idx, trigger=trigger, start=stamp(), first_delta=None,
                   first_body=None, usage={}, finish=None, body="")
        long = kind == "long"
        try:
            req = urllib.request.Request(url + "/chat/completions",
                                         json.dumps(build_payload(prompt, long)).encode(), headers)
            with urllib.request.urlopen(req, timeout=args.timeout) as response:
                for line in response:
                    if not line.startswith(b"data:"):
                        continue
                    raw = line[5:].strip()
                    if raw == b"[DONE]":
                        break
                    packet = json.loads(raw)
                    if packet.get("error"):
                        raise RuntimeError(str(packet["error"]))
                    if packet.get("usage"):
                        row["usage"] = packet["usage"]
                    for ch in packet.get("choices", []):
                        delta = ch.get("delta", {})
                        body = delta.get("content") or ""
                        # First token of any kind (content or reasoning).
                        if row["first_delta"] is None and (
                                body or delta.get("reasoning") or delta.get("reasoning_content")):
                            row["first_delta"] = stamp()
                            if long:
                                long_first.set()
                        # First content token: used for TTFT (some servers send a
                        # role-only event first, which is not counted).
                        if body and row["first_body"] is None:
                            row["first_body"] = stamp()
                        row["body"] += body
                        if ch.get("finish_reason"):
                            row["finish"] = ch["finish_reason"]
        except Exception as ex:
            row["error"] = repr(ex)
        row["end"] = stamp()
        if long:
            long_done.set()
        with lock:
            with (dest / "requests.jsonl").open("a", encoding="utf-8") as fp:
                fp.write(json.dumps(row) + "\n")
        return row

    with cf.ThreadPoolExecutor(max_workers=80) as pool:
        long_future = pool.submit(run_request, "long", 0, "baseline", fixture["prompt"])
        short = []
        due = args.first_offset
        sent_on_first = False
        tick = 0
        while not long_done.is_set():
            if long_first.is_set() and not sent_on_first:
                sent_on_first = True
                short.append(pool.submit(run_request, "short", len(short), "first-long-token",
                                         FIRST_TOKEN_PROMPT))
            if stamp() >= due:
                short.append(pool.submit(run_request, "short", len(short), "interval",
                                         SHORT_PROMPTS[tick % len(SHORT_PROMPTS)]))
                tick += 1
                due += args.interval
            long_done.wait(0.01)
        result = long_future.result()
        rows = [f.result() for f in short]

    for r in rows:
        t = r["start"]
        if t >= result["end"]:
            r["phase"] = "after"
        elif result["first_delta"] is not None and t >= result["first_delta"]:
            r["phase"] = "generation"
        else:
            r["phase"] = "prefill"
        r["ttft"] = r["first_body"] - t if r["first_body"] is not None else None
        r["elapsed"] = r["end"] - t

    hits = re.findall(r"(?<![A-Z0-9])[A-Z0-9]{8}(?![A-Z0-9])", result["body"])
    gold = fixture["gold"]
    out = dict(
        model=model,
        utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        interval_seconds=args.interval,
        first_offset_seconds=args.first_offset,
        fixture_hash=fixture_hash,
        gold=gold,
        ordered_hits=[i < len(hits) and hits[i] == g for i, g in enumerate(gold)],
        long=result,
        short=rows,
    )
    tmp = dest / "result.tmp"
    tmp.write_text(json.dumps(out, indent=2), encoding="utf-8")
    tmp.replace(dest / "result.json")

    prefill = [r["ttft"] for r in rows if r["phase"] == "prefill" and r["ttft"] is not None]
    print(f"long request: {result['end'] - result['start']:.1f} s, "
          f"gold {sum(out['ordered_hits'])}/{len(gold)}"
          + (f", error {result['error']}" if "error" in result else ""))
    if prefill:
        print(f"short queries during prefill: {len(prefill)}, "
              f"TTFT median {statistics.median(prefill):.2f} s "
              f"(min {min(prefill):.2f}, max {max(prefill):.2f})")


if __name__ == "__main__":
    main()
