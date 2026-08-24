#!/usr/bin/env python3
"""
patch_9router - Automated TokenHarbor (tokenbor) Provider & Free Models Patch for 9router
Author: Antigravity AI Pair Programmer
Usage:
    python apply_patch.py
    python apply_patch.py --db "C:\\path\\to\\data.sqlite"
    python apply_patch.py --add-key "thk_live_your_key_here" --email "user@example.com"
"""

import os
import sys
import json
import sqlite3
import uuid
import argparse
from datetime import datetime, timezone

# Target Node & Provider Settings
NODE_ID = "openai-compatible-chat-tokenbor"
PROVIDER_NAME = "tokenbor"
PREFIX = "tokenbor"
BASE_URL = "https://tokenharbor.ai/v1"
DEFAULT_MODEL = "mimo-v2.5:free"

# 3 Verified Free Working Models (200 OK)
FREE_MODELS = [
    {"id": "mimo-v2.5:free", "name": "mimo-v2.5:free", "type": "llm"},
    {"id": "deepseek-v4-flash:free", "name": "deepseek-v4-flash:free", "type": "llm"},
    {"id": "qwen3.8-27b:free", "name": "qwen3.8-27b:free", "type": "llm"}
]

# 17 Paid Models to Disable (Prevents 403 balance_zero errors)
PAID_MODELS_TO_DISABLE = [
    'th-orchestra', 'claude-opus-5', 'claude-sonnet-5', 'grok-4.6', 'kimi-k3',
    'glm-5.3', 'mimo-v2.5-pro', 'mimo-v2.5', 'deepseek-v4-pro', 'claude-fable-5',
    'deepseek-v4-flash', 'qwen3.8-27b', 'qwen3.8-max', 'gpt-5.6-luna', 'gpt-5.6-sol',
    'gpt-5.6-terra', 'gemini-3.7-flash'
]


def find_9router_db(custom_path=None):
    """Automatically find 9router SQLite database on Windows, Linux, or macOS."""
    if custom_path and os.path.isfile(custom_path):
        return os.path.abspath(custom_path)

    candidates = []
    
    # Windows paths
    if "APPDATA" in os.environ:
        candidates.append(os.path.join(os.environ["APPDATA"], "9router", "db", "data.sqlite"))
        candidates.append(os.path.join(os.environ["APPDATA"], "9router", "data.sqlite"))
    if "USERPROFILE" in os.environ:
        candidates.append(os.path.join(os.environ["USERPROFILE"], ".9router", "db", "data.sqlite"))
        candidates.append(os.path.join(os.environ["USERPROFILE"], ".9router", "data.sqlite"))

    # Unix/macOS paths
    home = os.path.expanduser("~")
    candidates.append(os.path.join(home, ".9router", "db", "data.sqlite"))
    candidates.append(os.path.join(home, ".9router", "data.sqlite"))
    candidates.append(os.path.join(home, ".config", "9router", "db", "data.sqlite"))
    candidates.append(os.path.join(home, ".local", "share", "9router", "db", "data.sqlite"))

    for c in candidates:
        if os.path.isfile(c):
            return os.path.abspath(c)

    # Default fallback path to create
    if "APPDATA" in os.environ:
        return os.path.join(os.environ["APPDATA"], "9router", "db", "data.sqlite")
    return os.path.join(home, ".9router", "db", "data.sqlite")


def apply_patch(db_path, new_key=None, email=None):
    print(f"[*] Target 9router SQLite database: {db_path}")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    now = datetime.now(timezone.utc).isoformat()

    # Ensure required tables exist
    cur.execute("""
    CREATE TABLE IF NOT EXISTS kv (
        scope TEXT NOT NULL,
        key TEXT NOT NULL,
        value TEXT NOT NULL,
        PRIMARY KEY (scope, key)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS providerNodes (
        id TEXT PRIMARY KEY,
        type TEXT NOT NULL,
        name TEXT NOT NULL,
        data TEXT NOT NULL,
        createdAt TEXT NOT NULL,
        updatedAt TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS providerConnections (
        id TEXT PRIMARY KEY,
        provider TEXT NOT NULL,
        authType TEXT NOT NULL DEFAULT 'api_key',
        name TEXT NOT NULL,
        email TEXT,
        priority INTEGER NOT NULL DEFAULT 0,
        isActive INTEGER NOT NULL DEFAULT 1,
        data TEXT NOT NULL,
        createdAt TEXT NOT NULL,
        updatedAt TEXT NOT NULL
    )
    """)

    print("[*] 1. Configuring providerNodes...")
    # Clean old invalid node IDs if any
    cur.execute("DELETE FROM providerNodes WHERE id='tokenbor' AND type='openai-compatible'")

    node_data = json.dumps({
        "prefix": PREFIX,
        "apiType": "chat",
        "baseUrl": BASE_URL,
        "defaultModel": DEFAULT_MODEL,
        "models": [
            {"id": fm["id"], "name": fm["name"]} for fm in FREE_MODELS
        ]
    })

    cur.execute("""
    INSERT INTO providerNodes (id, type, name, data, createdAt, updatedAt)
    VALUES (?, 'openai-compatible', ?, ?, ?, ?)
    ON CONFLICT(id) DO UPDATE SET
      type=excluded.type, name=excluded.name, data=excluded.data, updatedAt=excluded.updatedAt
    """, (NODE_ID, PROVIDER_NAME, node_data, now, now))

    print("[*] 2. Registering customModels in KV table...")
    for prefix in [PREFIX, NODE_ID]:
        for fm in FREE_MODELS:
            k = f"{prefix}|{fm['id']}|{fm['type']}"
            v = json.dumps({
                "providerAlias": prefix,
                "id": fm["id"],
                "type": fm["type"],
                "name": fm["name"]
            })
            cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('customModels', ?, ?)", (k, v))

    print("[*] 3. Configuring disabledModels (excluding 17 paid models)...")
    for prefix in [PREFIX, NODE_ID]:
        cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('disabledModels', ?, ?)",
                    (prefix, json.dumps(PAID_MODELS_TO_DISABLE)))

    print("[*] 4. Configuring global modelAliases...")
    for fm in FREE_MODELS:
        cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('modelAliases', ?, ?)",
                    (fm["id"], json.dumps(f"{PREFIX}/{fm['id']}")))
        cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('modelAliases', ?, ?)",
                    (fm["id"].replace(":", "-"), json.dumps(f"{PREFIX}/{fm['id']}")))

    print("[*] 5. Cleaning connection locks and error states...")
    cur.execute("SELECT id, data FROM providerConnections WHERE provider LIKE '%tokenbor%' OR provider=? OR provider='tokenbor'", (NODE_ID,))
    conns = cur.fetchall()
    for conn_id, data_str in conns:
        try:
            d = json.loads(data_str)
            keys_to_del = [k for k in d.keys() if k.startswith("modelLock_") or k in ["errorCode", "lastError", "lastErrorAt", "backoffLevel"]]
            for k in keys_to_del:
                del d[k]
            d["defaultModel"] = DEFAULT_MODEL
            d["testStatus"] = "active"
            d["providerSpecificData"] = {
                "prefix": PREFIX,
                "apiType": "chat",
                "baseUrl": BASE_URL,
                "nodeName": PROVIDER_NAME
            }
            cur.execute("""
            UPDATE providerConnections
            SET provider=?, data=?, isActive=1, updatedAt=?
            WHERE id=?
            """, (NODE_ID, json.dumps(d), now, conn_id))
        except Exception as ex:
            print(f"    [!] Error updating connection {conn_id}: {ex}")

    # If user provided a new key to inject
    if new_key:
        email_str = email or f"user_{uuid.uuid4().hex[:6]}@example.com"
        print(f"[*] 6. Injecting provided API key ({email_str})...")
        conn_data = json.dumps({
            "defaultModel": DEFAULT_MODEL,
            "apiKey": new_key.strip(),
            "testStatus": "active",
            "providerSpecificData": {
                "prefix": PREFIX,
                "apiType": "chat",
                "baseUrl": BASE_URL,
                "nodeName": PROVIDER_NAME
            }
        })
        cur.execute("SELECT id, name FROM providerConnections WHERE provider=? AND email=?", (NODE_ID, email_str))
        row = cur.fetchone()
        if row:
            cur.execute("UPDATE providerConnections SET data=?, isActive=1, updatedAt=? WHERE id=?",
                        (conn_data, now, row[0]))
            print(f"    [+] Updated existing connection: {row[1]}")
        else:
            cur.execute("SELECT COUNT(*) FROM providerConnections WHERE provider=?", (NODE_ID,))
            cnt = cur.fetchone()[0]
            label = f"{email_str.split('@')[0][:6]} #{cnt + 1}"
            cur.execute("""
            INSERT INTO providerConnections (id, provider, authType, name, email, priority, isActive, data, createdAt, updatedAt)
            VALUES (?, ?, 'api_key', ?, ?, 0, 1, ?, ?, ?)
            """, (str(uuid.uuid4()), NODE_ID, label, email_str, conn_data, now, now))
            print(f"    [+] Injected new connection: {label}")

    conn.commit()
    conn.close()

    print("\n========================================================")
    print(" [SUCCESS] 9router patch applied successfully!")
    print("========================================================")
    print(" Active Free Models:")
    for fm in FREE_MODELS:
        print(f"   - {PREFIX}/{fm['id']}  (Alias: {fm['id']})")
    print(f" Disabled Paid Models: {len(PAID_MODELS_TO_DISABLE)} models")
    print(" Next Step: Restart or reload your 9router server process.")
    print("========================================================\n")


def main():
    parser = argparse.ArgumentParser(description="Patch 9router for TokenHarbor (tokenbor) free models.")
    parser.add_argument("--db", type=str, default=None, help="Explicit path to data.sqlite")
    parser.add_argument("--add-key", type=str, default=None, help="Optional TokenHarbor API key to inject")
    parser.add_argument("--email", type=str, default=None, help="Optional email for the injected key")
    args = parser.parse_args()

    db_path = find_9router_db(args.db)
    if not os.path.exists(db_path):
        print(f"[!] Warning: Database not found at {db_path}. Will create new database with schema.")

    apply_patch(db_path, args.add_key, args.email)


if __name__ == "__main__":
    main()
