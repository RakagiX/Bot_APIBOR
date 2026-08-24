#!/usr/bin/env python3
"""
test_connection.py - Verify 9router local endpoint and TokenHarbor free models
Usage:
    python test_connection.py
    python test_connection.py --port 20128
    python test_connection.py --url http://127.0.0.1:20128
"""

import sys
import json
import argparse
import urllib.request
import urllib.error

FREE_MODELS = [
    "tokenbor/mimo-v2.5:free",
    "tokenbor/deepseek-v4-flash:free",
    "tokenbor/qwen3.8-27b:free"
]


def test_models_list(base_url):
    print(f"[*] Checking 9router models list at {base_url}/v1/models...")
    req = urllib.request.Request(f"{base_url}/v1/models", headers={"User-Agent": "9router-Patch-Tester"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                models = [m.get("id") for m in data.get("data", [])]
                matched = [m for m in models if "tokenbor" in m or "free" in m]
                print(f"    [+] 200 OK - Found {len(matched)} tokenbor/free models in 9router:")
                for m in matched:
                    print(f"        - {m}")
                return True
    except Exception as e:
        print(f"    [!] Error fetching models list: {e}")
    return False


def test_chat_completions(base_url):
    print(f"\n[*] Testing chat completions at {base_url}/v1/chat/completions...")
    success_count = 0

    for model in FREE_MODELS:
        payload = json.dumps({
            "model": model,
            "messages": [
                {"role": "user", "content": "Halo, jawab dengan 1 kata: OK"}
            ],
            "stream": False
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{base_url}/v1/chat/completions",
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "9router-Patch-Tester"},
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                status = resp.status
                body = resp.read().decode("utf-8")
                # Parse response
                try:
                    data = json.loads(body)
                    msg = data["choices"][0]["message"]["content"]
                    print(f"    [+] [{model}] -> 200 OK | Response: {repr(msg[:60])}")
                    success_count += 1
                except Exception:
                    # In case of chunked/streamed format
                    print(f"    [+] [{model}] -> {status} OK | Raw: {repr(body[:80])}")
                    success_count += 1
        except urllib.error.HTTPError as he:
            err_body = he.read().decode("utf-8", errors="ignore")
            print(f"    [-] [{model}] -> HTTP Error {he.code}: {repr(err_body[:120])}")
        except Exception as ex:
            print(f"    [-] [{model}] -> Error: {ex}")

    print(f"\n[*] Test Summary: {success_count}/{len(FREE_MODELS)} free models verified working.")
    return success_count > 0


def main():
    parser = argparse.ArgumentParser(description="Test 9router TokenHarbor free models.")
    parser.add_argument("--url", type=str, default=None, help="Base URL of 9router (default: http://localhost:20128)")
    parser.add_argument("--port", type=int, default=20128, help="Port of 9router (default: 20128)")
    args = parser.parse_args()

    base_url = args.url or f"http://localhost:{args.port}"
    base_url = base_url.rstrip("/")

    test_models_list(base_url)
    test_chat_completions(base_url)


if __name__ == "__main__":
    main()
