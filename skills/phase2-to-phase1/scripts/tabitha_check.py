#!/usr/bin/env python3
"""Minimal client for GET https://editor.tabitha.bible/check (same behaviour as skills/tabitha-editor-api).
The browser-like User-Agent is required: Cloudflare rejects the default Python UA with HTTP 403 / error 1010."""
import json, sys, time, urllib.parse, urllib.request
BASE = "https://editor.tabitha.bible"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36")

def check(text, retries=2, timeout=40):
    url = BASE + "/check?" + urllib.parse.urlencode({"text": text})
    err = ""
    for a in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            err = str(e)
            if a < retries: time.sleep(1.5 * 2 ** a)
    return {"error": err}

def walk(token):
    # Recurse into every nested dict/list: messages also sit under a token's
    # `pronoun` and `pairing` sub-objects, not only `sub_tokens`.
    for m in token.get("messages") or []:
        yield token.get("token", ""), m
    for key, val in token.items():
        if key == "messages":
            continue
        for child in (val if isinstance(val, list) else [val]):
            if isinstance(child, dict):
                yield from walk(child)

def messages(result, labels=("error", "warning")):
    return [{"token": tk, **m} for t in result.get("tokens", []) for tk, m in walk(t) if m.get("label") in labels]

if __name__ == "__main__":
    r = check(sys.argv[1])
    print(json.dumps({"status": r.get("status"), "back_translation": r.get("back_translation"),
                      "problems": messages(r), "error": r.get("error")}, indent=1, ensure_ascii=False))
