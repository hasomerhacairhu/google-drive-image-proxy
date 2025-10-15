import urllib.request
import json
import sys

paths = [
    "/debug/settings",
    "/debug/meta/1lg_2IIAR2vhUEsJoT7Jjml6039EJwOW0",
    "/id/1lg_2IIAR2vhUEsJoT7Jjml6039EJwOW0/",
]

base = "http://127.0.0.1:3000"

for p in paths:
    url = base + p
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            b = r.read()
            print(f"{p} -> {r.status} {r.getheader('Content-Type')} len={len(b)}")
            try:
                parsed = json.loads(b.decode())
                print(json.dumps(parsed, indent=2))
            except Exception:
                print(b[:200])
    except Exception as e:
        # If it's an HTTPError, try to read the response body for diagnostics
        try:
            from urllib.error import HTTPError
            if isinstance(e, HTTPError):
                body = e.read().decode('utf-8', errors='replace')
                print(f"{p} -> HTTPError {e.code}: {body}")
            else:
                print(f"{p} -> ERROR: {e!r}")
        except Exception:
            print(f"{p} -> ERROR: {e!r}")
        sys.stdout.flush()
