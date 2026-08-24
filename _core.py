#!/usr/bin/env python3
"""_core.py — botbor core (TokenHarbor Auto-Register & 9router Integration)"""
import requests, re, json, random, string, uuid, urllib.parse, time, sys, os, sqlite3, subprocess
from datetime import datetime, timezone

BASE = "https://tokenharbor.ai"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
DIR = os.path.dirname(os.path.abspath(__file__))
APIKEY_FILE = os.path.join(DIR, "apikeys.txt")
ACCOUNT_FILE = os.path.join(DIR, "accounts.json")
TEST_MODEL = "mimo-v2.5:free"

def find_9router_db():
    candidates = []
    if "APPDATA" in os.environ:
        candidates.append(os.path.join(os.environ["APPDATA"], "9router", "db", "data.sqlite"))
        candidates.append(os.path.join(os.environ["APPDATA"], "9router", "data.sqlite"))
    if "USERPROFILE" in os.environ:
        candidates.append(os.path.join(os.environ["USERPROFILE"], ".9router", "db", "data.sqlite"))
        candidates.append(os.path.join(os.environ["USERPROFILE"], ".9router", "data.sqlite"))

    home = os.path.expanduser("~")
    candidates.append(os.path.join(home, ".9router", "db", "data.sqlite"))
    candidates.append(os.path.join(home, ".9router", "data.sqlite"))
    candidates.append(os.path.join(home, ".config", "9router", "db", "data.sqlite"))
    candidates.append(os.path.join(home, ".local", "share", "9router", "db", "data.sqlite"))

    for p in candidates:
        if os.path.exists(p):
            return os.path.abspath(p)
    return candidates[0] if candidates else os.path.join(home, ".9router", "db", "data.sqlite")

NINE_ROUTER_DB = find_9router_db()
PROXY = os.environ.get("BOTBOR_PROXY", "")
if not PROXY:
    env_file = os.path.join(DIR, ".env")
    if os.path.exists(env_file):
        with open(env_file, encoding="utf-8", errors="ignore") as f:
            for line in f:
                if line.strip().startswith("BOTBOR_PROXY="):
                    PROXY = line.strip().split("=", 1)[1].strip().strip('"').strip("'")
P = {"http": PROXY, "https": PROXY} if PROXY else {}

def rand_pwd():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=12)) + '!Aa1'

def log(msg, level="INFO"):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"  [{ts}] [{level}] {msg}", flush=True)



def load_accounts():
    if os.path.exists(ACCOUNT_FILE):
        try:
            with open(ACCOUNT_FILE, encoding="utf-8", errors="ignore") as f: return json.load(f)
        except: return []
    return []

def save_accounts(accts):
    with open(ACCOUNT_FILE, "w", encoding="utf-8") as f: json.dump(accts, f, indent=2)

def load_keys():
    if os.path.exists(APIKEY_FILE):
        with open(APIKEY_FILE, encoding="utf-8", errors="ignore") as f:
            return [l.strip() for l in f if l.strip() and not l.startswith("#")]
    return []

def save_key(key):
    with open(APIKEY_FILE, "a", encoding="utf-8") as f: f.write(f"{key}\n")

def inject_to_9router(api_key, email, user_id=""):
    try:
        os.makedirs(os.path.dirname(NINE_ROUTER_DB), exist_ok=True)
        conn = sqlite3.connect(NINE_ROUTER_DB); cur = conn.cursor()
        now = datetime.now(timezone.utc).isoformat()
        
        # Ensure tables exist
        cur.execute("CREATE TABLE IF NOT EXISTS kv (scope TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL, PRIMARY KEY (scope, key))")
        cur.execute("CREATE TABLE IF NOT EXISTS providerNodes (id TEXT PRIMARY KEY, type TEXT NOT NULL, name TEXT NOT NULL, data TEXT NOT NULL, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL)")
        cur.execute("CREATE TABLE IF NOT EXISTS providerConnections (id TEXT PRIMARY KEY, provider TEXT NOT NULL, authType TEXT NOT NULL DEFAULT 'api_key', name TEXT NOT NULL, email TEXT, priority INTEGER NOT NULL DEFAULT 0, isActive INTEGER NOT NULL DEFAULT 1, data TEXT NOT NULL, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL)")

        NODE_ID = "openai-compatible-chat-tokenbor"
        
        # Ensure tokenbor is registered in providerNodes and free models configured
        try:
            paid_models = [
                'th-orchestra', 'claude-opus-5', 'claude-sonnet-5', 'grok-4.6', 'kimi-k3',
                'glm-5.3', 'mimo-v2.5-pro', 'mimo-v2.5', 'deepseek-v4-pro', 'claude-fable-5',
                'deepseek-v4-flash', 'qwen3.8-27b', 'qwen3.8-max', 'gpt-5.6-luna', 'gpt-5.6-sol',
                'gpt-5.6-terra', 'gemini-3.7-flash'
            ]
            for prefix in ["tokenbor", NODE_ID]:
                cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('disabledModels', ?, ?)",
                            (prefix, json.dumps(paid_models)))
                for fm in [
                    {"id": "mimo-v2.5:free", "name": "mimo-v2.5:free", "type": "llm"},
                    {"id": "deepseek-v4-flash:free", "name": "deepseek-v4-flash:free", "type": "llm"},
                    {"id": "qwen3.8-27b:free", "name": "qwen3.8-27b:free", "type": "llm"}
                ]:
                    cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('customModels', ?, ?)",
                                (f"{prefix}|{fm['id']}|{fm['type']}", json.dumps({"providerAlias": prefix, "id": fm["id"], "type": fm["type"], "name": fm["name"]})))

            for fm in ["mimo-v2.5:free", "deepseek-v4-flash:free", "qwen3.8-27b:free"]:
                cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('modelAliases', ?, ?)", (fm, json.dumps(f"tokenbor/{fm}")))
                cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('modelAliases', ?, ?)", (fm.replace(":", "-"), json.dumps(f"tokenbor/{fm}")))

            node_data = json.dumps({
                "prefix": "tokenbor", "apiType": "chat", "baseUrl": "https://tokenharbor.ai/v1",
                "defaultModel": "mimo-v2.5:free",
                "models": [
                    {"id": "mimo-v2.5:free", "name": "mimo-v2.5:free"},
                    {"id": "deepseek-v4-flash:free", "name": "deepseek-v4-flash:free"},
                    {"id": "qwen3.8-27b:free", "name": "qwen3.8-27b:free"}
                ]
            })
            cur.execute("""
                INSERT INTO providerNodes (id, type, name, data, createdAt, updatedAt)
                VALUES (?, 'openai-compatible', 'tokenbor', ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                  type=excluded.type, name=excluded.name, data=excluded.data, updatedAt=excluded.updatedAt
            """, (NODE_ID, node_data, now, now))
        except Exception:
            pass

        data = json.dumps({"defaultModel": "mimo-v2.5:free", "apiKey": api_key, "testStatus": "active",
            "providerSpecificData": {"prefix": "tokenbor", "apiType": "chat", "baseUrl": "https://tokenharbor.ai/v1", "nodeName": "tokenbor"}})
        
        cur.execute("SELECT id, name FROM providerConnections WHERE (provider='tokenbor' OR provider=?) AND email=?", (NODE_ID, email))
        existing = cur.fetchone()
        if existing:
            conn_id, label = existing[0], existing[1]
            cur.execute("UPDATE providerConnections SET provider=?, data=?, isActive=1, updatedAt=? WHERE id=?",
                        (NODE_ID, data, now, conn_id))
            conn.commit(); conn.close()
            return True, f"{label} (updated)"

        cur.execute("SELECT COUNT(*) FROM providerConnections WHERE provider='tokenbor' OR provider=?", (NODE_ID,))
        count = cur.fetchone()[0]
        conn_id = str(uuid.uuid4())
        label = f"{email.split('@')[0][:6]} #{count + 1}"
        cur.execute("INSERT INTO providerConnections (id, provider, authType, name, email, priority, isActive, data, createdAt, updatedAt) VALUES (?, ?, 'api_key', ?, ?, 0, 1, ?, ?, ?)",
            (conn_id, NODE_ID, label, email, data, now, now))
        conn.commit(); conn.close()
        return True, label
    except Exception as e: return False, str(e)[:60]

def inject_show_9router():
    try:
        if not os.path.exists(NINE_ROUTER_DB): return []
        conn = sqlite3.connect(NINE_ROUTER_DB); cur = conn.cursor()
        cur.execute("SELECT id, name, email, isActive FROM providerConnections WHERE provider='tokenbor' OR provider='openai-compatible-chat-tokenbor'")
        rows = cur.fetchall(); conn.close(); return rows
    except: return []

def test_free_model(api_key):
    try:
        r = requests.post(f"{BASE}/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": TEST_MODEL, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 5},
            proxies=P, timeout=15)
        if r.status_code == 200:
            d = r.json()
            return True, d.get("choices", [{}])[0].get("message", {}).get("content", "").strip()[:50]
        err = r.json().get("error", {}) if "application/json" in r.headers.get("content-type", "") else {}
        return False, f"HTTP {r.status_code}: {err.get('message', err.get('code', r.text[:60]))}"
    except Exception as e: return False, str(e)[:60]

def test_key(api_key):
    try:
        r = requests.get(f"{BASE}/v1/models", headers={"Authorization": f"Bearer {api_key}"}, proxies=P, timeout=10)
        return r.status_code == 200
    except: return False

def get_temp_email(s):
    # 1. Try mail.tm (Fast & reliable REST API)
    try:
        r = requests.get("https://api.mail.tm/domains", proxies=P, timeout=8)
        if r.status_code == 200:
            domains = r.json().get("hydra:member", [])
            if domains:
                domain = domains[0]["domain"]
                email = f"th_{uuid.uuid4().hex[:10]}@{domain}"
                pwd = f"P@ss{uuid.uuid4().hex[:8]}"
                r_acct = requests.post("https://api.mail.tm/accounts", json={"address": email, "password": pwd}, proxies=P, timeout=8)
                if r_acct.status_code in (200, 201):
                    r_tok = requests.post("https://api.mail.tm/token", json={"address": email, "password": pwd}, proxies=P, timeout=8)
                    token = r_tok.json().get("token")
                    if token:
                        return email, {"provider": "mailtm", "token": token}
    except Exception as e:
        log(f"mail.tm fallback: {e}", "WARN")

    # 2. Try guerrillamail.com
    try:
        r = requests.get("https://api.guerrillamail.com/ajax.php?f=get_email_address", proxies=P, timeout=8)
        if r.status_code == 200:
            d = r.json()
            email = d.get("email_addr")
            sid = d.get("sid_token")
            if email and sid:
                return email, {"provider": "guerrilla", "sid_token": sid}
    except Exception as e:
        log(f"guerrillamail fallback: {e}", "WARN")

    # 3. Try tempmail.id
    try:
        r = s.get("https://tempmail.id/index/index", headers={"X-Requested-With": "XMLHttpRequest"}, proxies=P, timeout=8)
        d = r.json()
        if "email" in d:
            return d["email"], {"provider": "tempmailid"}
    except Exception as e:
        log(f"tempmail.id fallback: {e}", "WARN")

    return None, None

def check_otp(s, email, meta, max_wait=35):
    provider = meta.get("provider", "tempmailid") if meta else "tempmailid"
    start = time.time()

    if provider == "mailtm":
        token = meta.get("token")
        headers = {"Authorization": f"Bearer {token}"}
        while time.time() - start < max_wait:
            try:
                r = requests.get("https://api.mail.tm/messages", headers=headers, proxies=P, timeout=8)
                if r.status_code == 200:
                    msgs = r.json().get("hydra:member", [])
                    for m in msgs:
                        r_detail = requests.get(f"https://api.mail.tm/messages/{m['id']}", headers=headers, proxies=P, timeout=8)
                        if r_detail.status_code == 200:
                            text = r_detail.json().get("text", "") + " " + r_detail.json().get("intro", "") + " " + r_detail.json().get("subject", "")
                            match = re.search(r'\b(\d{6})\b', text)
                            if match: return match.group(1)
            except Exception: pass
            time.sleep(3)
        return None

    if provider == "guerrilla":
        sid = meta.get("sid_token")
        while time.time() - start < max_wait:
            try:
                r = requests.get(f"https://api.guerrillamail.com/ajax.php?f=check_email&seq=0&sid_token={sid}", proxies=P, timeout=8)
                if r.status_code == 200:
                    items = r.json().get("list", [])
                    for item in items:
                        body = item.get("mail_body", "") + " " + item.get("mail_subject", "") + " " + item.get("mail_excerpt", "")
                        match = re.search(r'\b(\d{6})\b', body)
                        if match: return match.group(1)
            except Exception: pass
            time.sleep(3)
        return None

    # Fallback for tempmail.id
    name, domain = email.split("@")
    while time.time() - start < max_wait:
        try:
            r = s.get(f"https://tempmail.id/index/check?name={name}&domain={domain}",
                      headers={"X-Requested-With": "XMLHttpRequest"}, proxies=P, timeout=8)
            d = r.json()
            items = d if isinstance(d, list) else d.get("data", [])
            for item in items:
                text = str(item.get("content", item.get("subject", "")))
                m = re.search(r'\b(\d{6})\b', text)
                if m: return m.group(1)
        except Exception: pass
        time.sleep(3)
    return None

ACTION_SIGNUP = "607ec2c1a962aa81ad67a2483c54b0cfadfda875b2"
ACTION_VERIFY_PIN = "607c029ef036bd9165be6ab427946e5f60b39455ab"
ACTION_SEND_PIN = "4007e5590decdeb16d10d1c9ca399b4188548d24ac"
ACTION_KEY = "kb59e6b88b9f36883e58e38e7e48870c6"
ROUTER = urllib.parse.quote('["",{"children":["login",{"children":["__PAGE__",{},null,null,0]},null,null,0]},null,null,20]')

def make_signup_body(email, pwd):
    fp = str(uuid.uuid4())
    bd = "----WebKitFormBoundary" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
    parts = []
    def af(n, v=""):
        parts.append(f'--{bd}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}')
    af("1_$ACTION_REF_1")
    af("1_$ACTION_1:0", json.dumps({"id": ACTION_SIGNUP, "bound": "$@1"}))
    af("1_$ACTION_1:1", '["$undefined"]')
    af("1_$ACTION_KEY", ACTION_KEY)
    af("1_device_fingerprint", fp); af("1_timezone"); af("1_next")
    af("1_email", email); af("1_password", pwd); af("1_invite_code")
    af("0", '["$undefined","$K1"]')
    body = "\r\n".join(parts) + f"\r\n--{bd}--\r\n"
    headers = {
        "Content-Type": f"multipart/form-data; boundary={bd}",
        "Next-Action": ACTION_SIGNUP, "Next-Router-State-Tree": ROUTER,
        "User-Agent": UA, "Referer": f"{BASE}/login"
    }
    return body.encode(), headers

def verify_email(s, email, pwd, otp):
    bd = "----WebKitFormBoundary" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
    parts = []
    def af(n, v=""): parts.append(f'--{bd}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}')
    af("1_$ACTION_REF_1"); af("1_$ACTION_1:0", json.dumps({"id": ACTION_VERIFY_PIN, "bound": "$@1"}))
    af("1_$ACTION_1:1", '["$undefined"]'); af("1_$ACTION_KEY", ACTION_KEY)
    af("1_email", email); af("1_code", otp); af("0", '["$undefined","$K1"]')
    body = "\r\n".join(parts) + f"\r\n--{bd}--\r\n"
    r = s.post(f"{BASE}/login", data=body.encode(), headers={
        "Content-Type": f"multipart/form-data; boundary={bd}", "Next-Action": ACTION_VERIFY_PIN,
        "Next-Router-State-Tree": ROUTER, "User-Agent": UA, "Referer": f"{BASE}/login"
    }, proxies=P, timeout=15)
    return "error" not in r.text.lower() or "verified" in r.text.lower() or r.status_code == 200

def get_keys_from_page(s):
    try:
        r = s.get(f"{BASE}/apikeys", headers={"User-Agent": UA}, proxies=P, timeout=10)
        return re.findall(r'thk_live_[a-zA-Z0-9]{32,}', r.text)
    except: return []

def enable_free_consent(s):
    try:
        for action_id in ["60a6e0c034cb03e481b7e64177d13eb3be6e8da618", "a01490212df88da76c8c4fe7ef15c548a3130e5da5"]:
            bd = "----WebKitFormBoundary" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
            parts = []
            def af(n, v=""): parts.append(f'--{bd}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}')
            af("1_$ACTION_REF_1"); af("1_$ACTION_1:0", json.dumps({"id": action_id, "bound": "$@1"}))
            af("1_$ACTION_1:1", '["$undefined"]'); af("1_$ACTION_KEY", ACTION_KEY)
            af("0", '["$undefined","$K1"]')
            body = "\r\n".join(parts) + f"\r\n--{bd}--\r\n"
            s.post(f"{BASE}/apikeys", data=body.encode(), headers={
                "Content-Type": f"multipart/form-data; boundary={bd}", "Next-Action": action_id,
                "User-Agent": UA, "Referer": f"{BASE}/apikeys"
            }, proxies=P, timeout=10)
    except: pass

def register_one():
    s = requests.Session()
    log("Creating temp email...")
    email, meta = get_temp_email(s)
    if not email: return None, "Gagal mendapatkan email sementara"
    pwd = rand_pwd()
    log(f"Email ({meta.get('provider','unknown')}): {email}")

    log("Loading login page...")
    try: s.get(f"{BASE}/login", headers={"User-Agent": UA}, proxies=P, timeout=10)
    except Exception as e: return None, f"Gagal memuat login page: {e}"

    log("Submitting signup...")
    body, headers = make_signup_body(email, pwd)
    try:
        r = s.post(f"{BASE}/login", data=body, headers=headers, proxies=P, timeout=15)
        text = r.text
        if "needCaptcha" in text or "human check" in text.lower() or "cf-turnstile" in text.lower():
            return None, "Cloudflare Captcha aktif (Gunakan Proxy / jeda beberapa saat)"
        if '"error":' in text:
            m_err = re.search(r'"error":"([^"]+)"', text)
            err_msg = m_err.group(1) if m_err else "Signup error"
            return None, f"Signup ditolak: {err_msg}"
    except Exception as e: return None, f"Request signup gagal: {e}"

    log("Waiting for OTP email...")
    otp = check_otp(s, email, meta, max_wait=35)
    verified = False
    if not otp:
        return None, "Timeout menunggu OTP email"
    
    log(f"OTP received: {otp}")
    verified = verify_email(s, email, pwd, otp)
    log(f"Email verification: {'SUCCESS' if verified else 'FAILED'}")

    enable_free_consent(s)
    keys = get_keys_from_page(s)
    api_key = keys[0] if keys else ""

    if not api_key:
        return None, "Gagal mengekstrak API Key dari TokenHarbor"
    
    log(f"API Key: {api_key[:30]}...")

    return {
        "email": email, "password": pwd, "api_key": api_key,
        "verified": verified, "createdAt": datetime.now(timezone.utc).isoformat()
    }, None

def run_batch(count, inject=True):
    print(f"\n{'='*50}\n  Batch Register: {count} akun\n{'='*50}")
    accounts = load_accounts()
    success = 0
    for i in range(count):
        print(f"\n--- [{i+1}/{count}] ---")
        acct, err = register_one()
        if acct:
            accounts.append(acct); save_accounts(accounts); save_key(acct["api_key"])
            success += 1
            if inject:
                ok, msg = inject_to_9router(acct["api_key"], acct["email"])
                log(f"9router: {'OK' if ok else 'FAIL'} -> {msg}")
        else:
            log(f"Failed: {err}", "ERROR")
        if i < count - 1: time.sleep(2)
    return success

def cmd_create_one(inject=True):
    print(f"\n{'='*50}\n  Register 1 akun + test {TEST_MODEL}\n{'='*50}")
    account, err = register_one()
    if not account: print(f"\n  FAILED: {err}"); return
    accounts = load_accounts(); accounts.append(account); save_accounts(accounts); save_key(account["api_key"])
    print(); log(f"Testing {TEST_MODEL}...")
    ok, info = test_free_model(account["api_key"])
    log(f"Test: {'OK' if ok else 'FAIL'} {info}")
    v = "Y" if account.get("verified") else "N"; t = "Y" if ok else "N"
    print(f"\n  Email:    {account['email']}")
    print(f"  Password: {account['password']}")
    print(f"  Key:      {account['api_key'][:35]}...")
    print(f"  Verify:   {v} | Model: {t}")
    if inject:
        ans = input("\n  Inject ke 9router? (y/n): ").strip().lower()
        if ans in ("y", "yes", ""):
            injected, msg = inject_to_9router(account["api_key"], account["email"], account.get("userId", ""))
            print(f"  {'OK' if injected else 'FAIL'}: {msg}")

def cmd_test_all():
    keys = load_keys()
    if not keys: print("\n  No keys in apikeys.txt"); return
    print(f"\n  Testing {len(keys)} keys..."); ok = 0
    for i, k in enumerate(keys):
        valid, info = test_free_model(k)
        print(f"  {'OK' if valid else 'FAIL'} [{i+1}] {k[:35]}... -> {info}")
        if valid: ok += 1
    print(f"\n  {ok}/{len(keys)} valid")

def cmd_test_one():
    key = input("\n  Masukkan key: ").strip()
    if not key: print("  Empty"); return
    valid, info = test_free_model(key)
    print(f"  {'OK' if valid else 'FAIL'} {info}")

def cmd_inject_all():
    accounts = load_accounts()
    if not accounts: print("\n  No accounts in accounts.json"); return
    print(f"\n  Injecting {len(accounts)} accounts to 9router...")
    ok = 0
    for a in accounts:
        injected, msg = inject_to_9router(a["api_key"], a["email"], a.get("userId", ""))
        if injected: ok += 1
        print(f"  {'OK' if injected else 'FAIL'} {a['email']} -> {msg}")
    print(f"\n  [✓] Selesai: {ok}/{len(accounts)} akun berhasil diinjeksi ke 9router!")

def cmd_list():
    accts = load_accounts(); keys = load_keys()
    print(f"\n  Accounts: {len(accts)} | Keys: {len(keys)}")
    for i, a in enumerate(accts):
        print(f"  [{i+1}] {a['email']} | {a.get('api_key','?')[:35]}...")

def cmd_9router_list():
    rows = inject_show_9router()
    print(f"\n  9router tokenbor entries: {len(rows)}")
    for r in rows: print(f"  {r[0][:8]} | {r[1]} | {r[2]} | active={r[3]}")

def cmd_patch_9router():
    print(f"\n{'='*50}\n  Patch 9router (TokenHarbor Free Models)\n{'='*50}")
    try:
        patch_script = os.path.join(DIR, "patch_9router", "apply_patch.py")
        if os.path.exists(patch_script):
            res = subprocess.run([sys.executable, patch_script], capture_output=True, text=True)
            print(res.stdout)
            if res.stderr:
                print(res.stderr)
        else:
            db_path = find_9router_db()
            print(f"[*] Target DB: {db_path}")
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
            conn = sqlite3.connect(db_path); cur = conn.cursor()
            now = datetime.now(timezone.utc).isoformat()
            
            cur.execute("CREATE TABLE IF NOT EXISTS kv (scope TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL, PRIMARY KEY (scope, key))")
            cur.execute("CREATE TABLE IF NOT EXISTS providerNodes (id TEXT PRIMARY KEY, type TEXT NOT NULL, name TEXT NOT NULL, data TEXT NOT NULL, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL)")
            cur.execute("CREATE TABLE IF NOT EXISTS providerConnections (id TEXT PRIMARY KEY, provider TEXT NOT NULL, authType TEXT NOT NULL DEFAULT 'api_key', name TEXT NOT NULL, email TEXT, priority INTEGER NOT NULL DEFAULT 0, isActive INTEGER NOT NULL DEFAULT 1, data TEXT NOT NULL, createdAt TEXT NOT NULL, updatedAt TEXT NOT NULL)")
            
            paid_models = [
                'th-orchestra', 'claude-opus-5', 'claude-sonnet-5', 'grok-4.6', 'kimi-k3',
                'glm-5.3', 'mimo-v2.5-pro', 'mimo-v2.5', 'deepseek-v4-pro', 'claude-fable-5',
                'deepseek-v4-flash', 'qwen3.8-27b', 'qwen3.8-max', 'gpt-5.6-luna', 'gpt-5.6-sol',
                'gpt-5.6-terra', 'gemini-3.7-flash'
            ]
            free_models = [
                {"id": "mimo-v2.5:free", "name": "mimo-v2.5:free", "type": "llm"},
                {"id": "deepseek-v4-flash:free", "name": "deepseek-v4-flash:free", "type": "llm"},
                {"id": "qwen3.8-27b:free", "name": "qwen3.8-27b:free", "type": "llm"}
            ]
            
            for prefix in ["tokenbor", "openai-compatible-chat-tokenbor"]:
                cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('disabledModels', ?, ?)", (prefix, json.dumps(paid_models)))
                for fm in free_models:
                    cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('customModels', ?, ?)",
                                (f"{prefix}|{fm['id']}|{fm['type']}", json.dumps({"providerAlias": prefix, "id": fm["id"], "type": fm["type"], "name": fm["name"]})))
            
            for fm in free_models:
                cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('modelAliases', ?, ?)", (fm["id"], json.dumps(f"tokenbor/{fm['id']}")))
                cur.execute("INSERT OR REPLACE INTO kv (scope, key, value) VALUES ('modelAliases', ?, ?)", (fm["id"].replace(":", "-"), json.dumps(f"tokenbor/{fm['id']}")))
            
            node_data = json.dumps({
                "prefix": "tokenbor", "apiType": "chat", "baseUrl": "https://tokenharbor.ai/v1",
                "defaultModel": "mimo-v2.5:free",
                "models": [{"id": "mimo-v2.5:free", "name": "mimo-v2.5:free"}, {"id": "deepseek-v4-flash:free", "name": "deepseek-v4-flash:free"}, {"id": "qwen3.8-27b:free", "name": "qwen3.8-27b:free"}]
            })
            cur.execute("""
                INSERT INTO providerNodes (id, type, name, data, createdAt, updatedAt)
                VALUES ('openai-compatible-chat-tokenbor', 'openai-compatible', 'tokenbor', ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                  type=excluded.type, name=excluded.name, data=excluded.data, updatedAt=excluded.updatedAt
            """, (node_data, now, now))
            conn.commit(); conn.close()
            print("  [SUCCESS] 9router patch berhasil diterapkan!")
    except Exception as e:
        print(f"  [ERROR] Gagal patch 9router: {e}")

def menu():
    print(f"""
  =========================================================
   ApiBor - TokenHarbor Auto-Register & 9router Manager
   Created by Stealth - ConFeX - CCP
  =========================================================
  Model Default: {TEST_MODEL}

  [1] Buat 1 akun (+ test + inject)
  [2] Buat batch (N akun)
  [3] Test semua API key
  [4] List akun & key
  [5] Test 1 key (input)
  [6] Inject semua ke 9router (Fixed)
  [7] Lihat 9router entries (Fixed)
  [8] Patch 9router (Konfigurasi Free Models & Node)
  [0] Exit""")

def main():
    args = sys.argv[1:]
    if not args:
        while True:
            menu()
            choice = input("  Pilih: ").strip()
            if choice == "1": cmd_create_one()
            elif choice == "2":
                n = input("  Jumlah: ").strip()
                inj = input("  Inject? (y/n): ").strip().lower()
                if n.isdigit() and int(n) > 0:
                    ok = run_batch(int(n), inject=inj in ("y", "yes", ""))
                    print(f"\n  Done: {ok}/{int(n)}")
            elif choice == "3": cmd_test_all()
            elif choice == "4": cmd_list()
            elif choice == "5": cmd_test_one()
            elif choice == "6": cmd_inject_all()
            elif choice == "7": cmd_9router_list()
            elif choice == "8": cmd_patch_9router()
            elif choice == "0": print("  Bye!"); break
    elif args[0] == "1": cmd_create_one("--no-inject" not in args)
    elif args[0] == "batch":
        n = int(args[1]) if len(args) > 1 else 5
        inject = "--inject" in args
        ok = run_batch(n, inject=inject)
        print(f"\n  Done: {ok}/{n}")
    elif args[0] == "test": cmd_test_all()
    elif args[0] == "list": cmd_list()
    elif args[0] == "inject": cmd_inject_all()
    elif args[0] == "9router": cmd_9router_list()
    elif args[0] == "patch": cmd_patch_9router()
    else: print(f"Usage: {sys.argv[0]} [1|batch N [--inject]|test|list|inject|9router|patch]")

if __name__ == "__main__": main()
