import asyncio, datetime, hashlib, importlib, inspect, json, os, pkgutil, platform, random, re, sqlite3, subprocess, tempfile, time, urllib.request
import flet as ft, httpx

for _cls, _attrs in (
    ("Padding", {"only": lambda left=0, top=0, right=0, bottom=0: ft.Padding(left=left, top=top, right=right, bottom=bottom), "all": lambda v: ft.Padding(left=v, top=v, right=v, bottom=v), "symmetric": lambda vertical=0, horizontal=0: ft.Padding(left=horizontal, top=vertical, right=horizontal, bottom=vertical)}),
    ("Margin", {"only": lambda left=0, top=0, right=0, bottom=0: ft.Margin(left=left, top=top, right=right, bottom=bottom), "all": lambda v: ft.Margin(left=v, top=v, right=v, bottom=v), "symmetric": lambda vertical=0, horizontal=0: ft.Margin(left=horizontal, top=vertical, right=horizontal, bottom=vertical)}),
    ("Border", {"all": lambda width=1, color=None: ft.Border(top=ft.BorderSide(width, color), right=ft.BorderSide(width, color), bottom=ft.BorderSide(width, color), left=ft.BorderSide(width, color))}),
    ("BorderRadius", {"all": lambda v: ft.BorderRadius(top_left=v, top_right=v, bottom_left=v, bottom_right=v)}),
):
    _obj = getattr(ft, _cls, None)
    if _obj:
        for _k, _fn in _attrs.items():
            if not hasattr(_obj, _k):
                setattr(_obj, _k, staticmethod(_fn))
        _low = getattr(ft, re.sub(r'(?<!^)(?=[A-Z])', '_', _cls).lower(), None)
        if _low and not hasattr(_low, "all"):
            for _k in _attrs:
                if hasattr(_obj, _k):
                    setattr(_low, _k, getattr(_obj, _k))

APP_VERSION, WEBSITE_URL, LICENSE_URL, CREATOR_ID = "3.6.0", "https://v3xsys.pages.dev/", "https://selfbot-license.krymyhady314.workers.dev", "@V3XSYS"
BG_GALAXY, BG_CARD, BG_INPUT = "#030306", "#0A0A12", "#12121D"
RED_PRIMARY, RED_DARK, RED_NEON, RED_LIGHT = "#DC2626", "#991B1B", "#FF1E42", "#EF4444"
BORDER_CRIMSON, BORDER_ACTIVE, TEXT_WHITE, TEXT_MUTED = "#450A0A", "#EF4444", "#FFFFFF", "#CBD5E1"
TEHRAN_TZ = datetime.timezone(datetime.timedelta(hours=3, minutes=30))

STORAGE_DIR = os.getenv("FLET_APP_STORAGE_DATA") or tempfile.gettempdir()
os.makedirs(STORAGE_DIR, exist_ok=True)
DEV_FILE, LIC_FILE, SESSION_PATH = os.path.join(STORAGE_DIR, "v3x_dev.txt"), os.path.join(STORAGE_DIR, "v3x_lic.json"), os.path.join(STORAGE_DIR, "v3x_splus")
SAVED_MSGS_FILE, CLOCK_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_saved_msgs.json"), os.path.join(STORAGE_DIR, "v3x_clock_cfg.json")
ADD_HISTORY_FILE, EXTRA_ACCS_FILE = os.path.join(STORAGE_DIR, "v3x_add_history.json"), os.path.join(STORAGE_DIR, "v3x_extra_accs.json")
JOINED_LINKS_FILE = os.path.join(STORAGE_DIR, "v3x_joined_links.json")

LINK_PATTERN = re.compile(r"(?:https?://)?(?:www\.)?(?:splus\.ir|sapp\.ir|soroush\.me|t\.me)/(?:joingroup/|joinchat/|\+)?[A-Za-z0-9_\-]{4,}", re.I)

def bind_async(fn, *args):
    async def _h(e): await fn(e, *args)
    return _h

def boost_sqlite_session(client=None, base_path: str = SESSION_PATH):
    try:
        conn = getattr(getattr(client, "session", None), "_conn", None)
        if conn is not None:
            conn.execute("PRAGMA journal_mode=WAL;"); conn.execute("PRAGMA synchronous=OFF;")
            conn.execute("PRAGMA temp_store=MEMORY;"); conn.execute("PRAGMA cache_size=-8000;"); return
    except Exception: pass
    prefix = os.path.basename(base_path)
    for fn in os.listdir(STORAGE_DIR):
        if fn.startswith(prefix) and not fn.endswith(("-wal", "-shm")):
            try:
                con = sqlite3.connect(os.path.join(STORAGE_DIR, fn), timeout=1.0)
                con.execute("PRAGMA journal_mode=WAL;"); con.execute("PRAGMA synchronous=OFF;"); con.close()
            except Exception: pass

def load_json(path: str, default):
    try:
        if os.path.exists(path):
            data = json.load(open(path, "r", encoding="utf-8"))
            if isinstance(default, dict) and isinstance(data, dict): return {**default, **data}
            if isinstance(default, list) and isinstance(data, list): return data
    except Exception: pass
    return dict(default) if isinstance(default, dict) else list(default)

def save_json(path: str, data):
    try: json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception: pass

def parse_ver(v: str) -> tuple[int, ...]:
    nums = re.findall(r"\d+", str(v or "0"))
    return tuple(int(x) for x in nums) if nums else (0,)

def get_device_id() -> str:
    parts = [platform.system(), platform.machine(), platform.node()]
    for p in ("ro.product.brand", "ro.product.model", "ro.product.device", "ro.build.id"):
        try:
            out = subprocess.check_output(["getprop", p], stderr=subprocess.DEVNULL, timeout=1).decode().strip()
            if out: parts.append(out)
        except Exception: pass
    did = "V3X-" + hashlib.sha256("|".join(parts).encode()).hexdigest()[:16].upper()
    try: open(DEV_FILE, "w", encoding="utf-8").write(did)
    except Exception: pass
    return did

def notify_android(cmd: str):
    def _p():
        try: urllib.request.urlopen(f"http://127.0.0.1:48391/{cmd}", timeout=0.6).read()
        except Exception: pass
    try: asyncio.get_running_loop().run_in_executor(None, _p)
    except Exception: _p()

def format_clock(style: str = "bold") -> str:
    raw = datetime.datetime.now(TEHRAN_TZ).strftime("%H:%M")
    if style == "bold": return raw.translate(str.maketrans("0123456789", "𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗"))
    if style == "mono": return raw.translate(str.maketrans("0123456789", "𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿"))
    return raw

def strip_clock(name: str) -> str:
    return re.sub(r"\s*[\|•\-–—]?\s*[0-9𝟎-𝟗𝟶-𝟿]{2}:[0-9𝟎-𝟗𝟶-𝟿]{2}\s*$", "", (name or "").strip()).strip()

def clean_key(raw: str) -> str:
    txt = re.sub(r"[\u200b-\u200f\ufeff`\"'\s]", "", str(raw or "").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩–—−", "01234567890123456789---")))
    m = re.search(r"(V3X-[A-Za-z0-9\-_]{3,})", txt, re.I)
    return m.group(1).upper() if m else txt.upper()

def normalize_phone_formats(raw: str) -> list[str]:
    s = (raw or "").strip()
    d = "".join(ch for ch in s if ch.isdigit())
    if not d: return []
    if d.startswith("09") and len(d) == 11:
        p98 = "98" + d[1:]
        return [p98, f"+{p98}", d]
    if d.startswith("989") and len(d) == 12:
        return [d, f"+{d}", "0" + d[2:]]
    if d.startswith("9") and len(d) == 10:
        p98 = "98" + d
        return [p98, f"+{p98}", "0" + d]
    if len(d) >= 8:
        return [f"+{d}", d] if s.startswith("+") else [d, f"+{d}"]
    return []

def extract_invite_links(text: str) -> list[str]:
    if not text: return []
    found, seen = [], set()
    for m in LINK_PATTERN.finditer(text):
        raw = m.group(0).strip().rstrip(".,;:!?)\"'»")
        full = raw if raw.lower().startswith("http") else f"https://{raw}"
        norm = full.lower()
        if norm not in seen:
            seen.add(norm)
            found.append(full)
    return found

def extract_invite_hash(link: str) -> str:
    s = (link or "").strip().rstrip("/")
    for marker in ("joingroup/", "joinchat/", "/+"):
        idx = s.lower().find(marker)
        if idx != -1:
            return s[idx + len(marker):].split("?")[0].strip()
    tail = s.split("/")[-1].split("?")[0].strip()
    return tail.lstrip("+")

def detect_plan(d: dict, ck: str) -> str:
    for k in ("plan", "tier", "type", "edition", "package", "license_type", "role", "level"):
        val = str(d.get(k) or "").lower().strip()
        if any(x in val for x in ("ultra", "آلترا", "الترا")): return "ultra"
        if any(x in val for x in ("pro", "پرو")): return "pro"
    if d.get("ultra") is True or d.get("is_ultra") is True: return "ultra"
    msg = str(d.get("message") or d.get("msg") or "").lower()
    if any(x in msg for x in ("ultra", "آلترا", "الترا")): return "ultra"
    if "ULTRA" in ck.upper(): return "ultra"
    return "pro"

async def check_license(raw_key: str, did: str) -> tuple[str, str, str, str, str]:
    ck = clean_key(raw_key)
    if not ck: return "ERROR", "لطفاً کلید لایسنس را وارد کنید.", "", WEBSITE_URL, "pro"
    payload = {"action": "verify", "source": "app", "key": ck, "license": ck, "hwid": did, "device_id": did, "app_version": APP_VERSION}
    base, err = LICENSE_URL.rstrip("/"), "عدم اتصال به سرور لایسنس؛ اینترنت خود را بررسی کنید."
    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as http:
        for mode, url in (("POST", f"{base}/api/verify"), ("POST", f"{base}/verify"), ("GET", f"{base}/verify"), ("GET", base), ("POST", base)):
            try:
                r = await (http.post(url, params=payload, json=payload) if mode == "POST" else http.get(url, params=payload))
                if r.status_code in (404, 405): continue
                d = r.json()
                if not isinstance(d, dict): continue
                upd = str(d.get("update_url") or d.get("download_url") or WEBSITE_URL)
                sv, mv = str(d.get("status", "")).lower().strip(), str(d.get("min_version") or d.get("required_version") or "").strip()
                if d.get("force_update") or d.get("outdated") or sv in ("outdated", "update_required", "disabled") or (mv and parse_ver(APP_VERSION) < parse_ver(mv)):
                    return "OUTDATED", str(d.get("message") or f"نسخه فعلی ({APP_VERSION}) غیرفعال شده است."), ck, upd, "pro"
                if d.get("valid") or d.get("ok") or d.get("success") or sv in ("valid", "ok", "active", "success"):
                    plan = detect_plan(d, ck)
                    return "OK", str(d.get("message") or d.get("msg") or "لایسنس تایید شد ✅"), ck, upd, plan
                msg = d.get("message") or d.get("error") or d.get("reason") or d.get("msg")
                if msg: return "ERROR", str(msg), ck, upd, "pro"
            except Exception as e: err = f"خطا در ارتباط با سرور: {e}"
    return "ERROR", err, ck, WEBSITE_URL, "pro"

def create_splus_client(sess_path: str = SESSION_PATH):
    import splusthon
    cls = next((getattr(splusthon, n) for n in ("SPlusClient", "Client", "SoroushClient", "UserClient") if inspect.isclass(getattr(splusthon, n, None))), None)
    if cls is None and hasattr(splusthon, "__path__"):
        for _, mn, _ in pkgutil.walk_packages(splusthon.__path__, "splusthon."):
            try:
                m = importlib.import_module(mn)
                cls = next((o for n, o in inspect.getmembers(m, inspect.isclass) if o.__module__ == mn and "client" in n.lower() and "base" not in n.lower()), None)
                if cls: break
            except Exception: pass
    if cls is None: raise RuntimeError("کلاس کلاینت در splusthon یافت نشد")
    try: c = cls(sess_path, connection_retries=-1, retry_delay=1, auto_reconnect=True)
    except TypeError: c = cls(sess_path)
    boost_sqlite_session(c, sess_path)
    return c

async def apply_profile_name(c, first: str, last: str):
    fn = getattr(c, "update_profile", None)
    if callable(fn):
        r = fn(first_name=first, last_name=last)
        if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=8.0)
        return
    for mp in ("splusthon.tl.functions.account", "splusthon.functions.account"):
        try:
            req = getattr(importlib.import_module(mp), "UpdateProfileRequest", None)
            if req: await asyncio.wait_for(c(req(first_name=first, last_name=last)), timeout=8.0); return
        except Exception: pass
    raise RuntimeError("متد تغییر نام پروفایل یافت نشد.")

async def to_list(res, timeout: float = 12.0) -> list:
    if res is None: return []
    if hasattr(res, "__aiter__"):
        out = []
        async for x in res:
            out.append(x)
            if len(out) >= 2500: break
        return out
    if inspect.isawaitable(res): res = await asyncio.wait_for(res, timeout=timeout)
    if res is None: return []
    if hasattr(res, "__aiter__"):
        out = []
        async for x in res:
            out.append(x)
            if len(out) >= 2500: break
        return out
    if isinstance(res, list): return res
    out = []
    for a in ("dialogs", "chats", "messages", "users", "participants", "members", "in_chat_members", "group_members", "items", "results"):
        v = getattr(res, a, None) if not isinstance(res, dict) else res.get(a)
        if isinstance(v, list) and v:
            out.extend(v)
    if out: return out
    if isinstance(res, dict):
        for k in ("data", "result", "chat", "group", "full_chat"):
            sub = res.get(k)
            if isinstance(sub, dict):
                for a in ("participants", "members", "in_chat_members", "group_members", "users", "items"):
                    if isinstance(sub.get(a), list): out.extend(sub[a])
            elif isinstance(sub, list):
                out.extend(sub)
        return out
    try: return list(res)
    except Exception: return []

def extract_all_uids(obj) -> set[str]:
    out = set()
    if obj is None: return out
    if isinstance(obj, (int, str)):
        s = str(obj).strip()
        if s and s != "0" and not s.startswith(("-", "g0", "c0")): out.add(s)
        return out
    if isinstance(obj, dict):
        if obj.get("user") is not None: out.update(extract_all_uids(obj["user"]))
        for k in ("member_guid", "user_guid", "user_id", "id", "guid", "peer_id"):
            v = obj.get(k)
            if v is not None:
                s = str(v).strip()
                if s and s != "0" and not s.startswith(("-", "g0", "c0")): out.add(s)
        return out
    u = getattr(obj, "user", None)
    if u is not None: out.update(extract_all_uids(u))
    for k in ("member_guid", "user_guid", "user_id", "id", "guid", "peer_id"):
        v = getattr(obj, k, None)
        if v is not None:
            if isinstance(v, (int, str)):
                s = str(v).strip()
                if s and s != "0" and not s.startswith(("-", "g0", "c0")): out.add(s)
            else:
                out.update(extract_all_uids(v))
    return out

def extract_uid(obj) -> str:
    if obj is None: return ""
    if isinstance(obj, (int, str)):
        s = str(obj).strip()
        return s if s and s != "0" and not s.startswith(("-", "g0", "c0")) else ""
    if isinstance(obj, dict):
        for k in ("member_guid", "user_guid", "user_id", "id", "guid", "peer_id"):
            if obj.get(k): return str(obj[k]).strip()
        if "user" in obj: return extract_uid(obj["user"])
        return ""
    u = getattr(obj, "user", None)
    if u is not None:
        r = extract_uid(u)
        if r: return r
    for k in ("member_guid", "user_guid", "user_id", "id", "guid"):
        v = getattr(obj, k, None)
        if v is not None:
            if isinstance(v, (int, str)):
                s = str(v).strip()
                if s and s != "0" and not s.startswith(("-", "g0", "c0")): return s
            else:
                r = extract_uid(v)
                if r: return r
    return ""

def is_self_obj(obj, my_ids: set[str]) -> bool:
    if obj is None or not my_ids: return True
    if not isinstance(obj, (int, str, dict)):
        if getattr(obj, "is_self", False): return True
        u = getattr(obj, "user", None)
        if u is not None and getattr(u, "is_self", False): return True
    elif isinstance(obj, dict):
        if obj.get("is_self") or (isinstance(obj.get("user"), dict) and obj["user"].get("is_self")): return True
    uids = extract_all_uids(obj)
    if not uids or any(x in ("0", "-1", "me", "self") for x in uids): return True
    return bool(uids & my_ids)

def is_invalid_user_obj(obj) -> bool:
    if obj is None or isinstance(obj, (int, str)): return False
    if isinstance(obj, dict):
        if obj.get("bot") or obj.get("is_bot") or obj.get("deleted"): return True
        u = obj.get("user")
        return bool(isinstance(u, dict) and (u.get("bot") or u.get("is_bot") or u.get("deleted")))
    if getattr(obj, "bot", False) or getattr(obj, "is_bot", False) or getattr(obj, "deleted", False): return True
    u = getattr(obj, "user", None)
    return bool(u is not None and (getattr(u, "bot", False) or getattr(u, "is_bot", False) or getattr(u, "deleted", False)))

def is_perm_denied(err_str: str) -> bool:
    low = (err_str or "").lower()
    if any(k in low for k in ("user_admin", "creator", "participant_id_invalid")):
        return False
    return any(k in low for k in ("chat_admin_required", "admin_rank", "right_forbidden", "forbidden", "403", "not_admin", "دسترسی", "ادمین نیستید"))

def is_group_cap_error(err_str: str) -> bool:
    low = (err_str or "").lower()
    return any(k in low for k in ("users_too_much", "chat_member_add_limit", "group_full", "chat_full", "سقف اعضای", "تکمیل ظرفیت"))

def prebuild_kick_callers(c, peer_cands: list) -> list:
    callers = []
    kp = getattr(c, "kick_participant", None)
    ep = getattr(c, "edit_permissions", None)
    dyn_fns = []
    for mn in dir(c):
        if mn.startswith("_"): continue
        low = mn.lower()
        if any(w in low for w in ("kick", "ban", "remove")) and any(w in low for w in ("user", "member", "participant")):
            fn = getattr(c, mn, None)
            if callable(fn): dyn_fns.append((mn, fn))
    for idx_p, p in enumerate(peer_cands[:3]):
        if callable(kp):
            callers.append((f"kp_obj_{idx_p}", lambda u_obj, u_id, pr=p: kp(pr, u_obj)))
            callers.append((f"kp_id_{idx_p}", lambda u_obj, u_id, pr=p: kp(pr, u_id)))
        if callable(ep):
            callers.append((f"ep_obj_{idx_p}", lambda u_obj, u_id, pr=p: ep(pr, u_obj, view_messages=False)))
            callers.append((f"ep_id_{idx_p}", lambda u_obj, u_id, pr=p: ep(pr, u_id, view_messages=False)))
        for mn, fn in dyn_fns:
            callers.append((f"{mn}_id_{idx_p}", lambda u_obj, u_id, f=fn, pr=p: f(pr, u_id)))
            callers.append((f"{mn}_obj_{idx_p}", lambda u_obj, u_id, f=fn, pr=p: f(pr, u_obj)))
    return callers

def prebuild_batch_add_callers(c, peer_cands: list) -> list:
    callers = []
    itc = getattr(c, "invite_to_channel", None)
    for idx_p, p in enumerate(peer_cands[:2]):
        if callable(itc):
            callers.append((f"b_itc_obj_{idx_p}", lambda u_objs, u_ids, pr=p: itc(pr, u_objs)))
            callers.append((f"b_itc_id_{idx_p}", lambda u_objs, u_ids, pr=p: itc(pr, u_ids)))
    if callable(c):
        for idx_p, p in enumerate(peer_cands[:2]):
            try:
                inv_req = getattr(importlib.import_module("splusthon.tl.functions.channels"), "InviteToChannelRequest", None)
                if inv_req:
                    callers.append((f"b_tl_inv_obj_{idx_p}", lambda u_objs, u_ids, pr=p, rq=inv_req: c(rq(pr, u_objs))))
                    callers.append((f"b_tl_inv_id_{idx_p}", lambda u_objs, u_ids, pr=p, rq=inv_req: c(rq(pr, u_ids))))
            except Exception: pass
    return callers

def prebuild_add_callers(c, peer_cands: list) -> list:
    callers = []
    itc = getattr(c, "invite_to_channel", None)
    acu = getattr(c, "add_chat_user", None)
    dyn_fns = []
    for mn in dir(c):
        if mn.startswith("_"): continue
        low = mn.lower()
        if any(w in low for w in ("kick", "ban", "remove", "delete", "get", "iter", "edit")):
            continue
        if any(w in low for w in ("add", "invite")) and any(w in low for w in ("user", "member", "participant", "channel", "chat")):
            fn = getattr(c, mn, None)
            if callable(fn): dyn_fns.append((mn, fn))

    for idx_p, p in enumerate(peer_cands[:3]):
        if callable(itc):
            callers.append((f"itc_list_obj_{idx_p}", lambda u_obj, u_id, pr=p: itc(pr, [u_obj])))
            callers.append((f"itc_obj_{idx_p}", lambda u_obj, u_id, pr=p: itc(pr, u_obj)))
            callers.append((f"itc_list_id_{idx_p}", lambda u_obj, u_id, pr=p: itc(pr, [u_id])))
            callers.append((f"itc_id_{idx_p}", lambda u_obj, u_id, pr=p: itc(pr, u_id)))
        if callable(acu):
            callers.append((f"acu_obj_fwd_{idx_p}", lambda u_obj, u_id, pr=p: acu(pr, u_obj, 10)))
            callers.append((f"acu_id_fwd_{idx_p}", lambda u_obj, u_id, pr=p: acu(pr, u_id, 10)))
            callers.append((f"acu_obj_{idx_p}", lambda u_obj, u_id, pr=p: acu(pr, u_obj)))
            callers.append((f"acu_id_{idx_p}", lambda u_obj, u_id, pr=p: acu(pr, u_id)))
        for mn, fn in dyn_fns:
            callers.append((f"{mn}_lobj_{idx_p}", lambda u_obj, u_id, f=fn, pr=p: f(pr, [u_obj])))
            callers.append((f"{mn}_obj_{idx_p}", lambda u_obj, u_id, f=fn, pr=p: f(pr, u_obj)))
            callers.append((f"{mn}_id_{idx_p}", lambda u_obj, u_id, f=fn, pr=p: f(pr, u_id)))
            callers.append((f"{mn}_lid_{idx_p}", lambda u_obj, u_id, f=fn, pr=p: f(pr, [u_id])))

    if callable(c):
        for idx_p, p in enumerate(peer_cands[:2]):
            try:
                inv_req = getattr(importlib.import_module("splusthon.tl.functions.channels"), "InviteToChannelRequest", None)
                if inv_req:
                    callers.append((f"tl_inv_obj_{idx_p}", lambda u_obj, u_id, pr=p, rq=inv_req: c(rq(pr, [u_obj]))))
                    callers.append((f"tl_inv_id_{idx_p}", lambda u_obj, u_id, pr=p, rq=inv_req: c(rq(pr, [u_id]))))
            except Exception: pass
            try:
                add_req = getattr(importlib.import_module("splusthon.tl.functions.messages"), "AddChatUserRequest", None)
                if add_req and isinstance(p, int):
                    callers.append((f"tl_add_obj_{idx_p}", lambda u_obj, u_id, pr=abs(p), rq=add_req: c(rq(pr, u_obj, 10))))
                    callers.append((f"tl_add_id_{idx_p}", lambda u_obj, u_id, pr=abs(p), rq=add_req: c(rq(pr, u_id, 10))))
            except Exception: pass

    return callers

def make_btn(label: str, on_click, bgcolor: str = RED_PRIMARY, color: str = TEXT_WHITE, height: int = 40, kind: str = "filled", expand: bool = False):
    lbl = ft.Text(label, color=color, weight=ft.FontWeight.W_600, size=12)
    if kind == "outlined": return (getattr(ft, "OutlinedButton", None) or ft.ElevatedButton)(content=lbl, on_click=on_click, height=height, expand=expand), lbl
    if kind == "text": return (getattr(ft, "TextButton", None) or ft.ElevatedButton)(content=lbl, on_click=on_click, expand=expand), lbl
    return (getattr(ft, "ElevatedButton", None) or getattr(ft, "Button", None))(content=lbl, bgcolor=bgcolor, color=color, height=height, on_click=on_click, expand=expand), lbl

def make_toggle(title: str, sub: str, init: bool, on_toggle):
    ref = {"val": bool(init)}
    bt = ft.Text("✅ روشن" if ref["val"] else "⭕ خاموش", size=12, weight=ft.FontWeight.BOLD, color="#10B981" if ref["val"] else RED_NEON)
    bb = ft.Container(padding=ft.Padding.symmetric(horizontal=12, vertical=6), border_radius=ft.BorderRadius.all(10), bgcolor="#06281E" if ref["val"] else "#26080E", border=ft.Border.all(1.5, "#10B981" if ref["val"] else RED_NEON), content=bt)
    card = ft.Container(padding=ft.Padding.all(11), border_radius=ft.BorderRadius.all(12), ink=True, bgcolor="#0C1F1A" if ref["val"] else "#180A10", border=ft.Border.all(1.5, "#10B981" if ref["val"] else BORDER_ACTIVE), content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, spacing=8, controls=[ft.Column(spacing=2, expand=True, controls=[ft.Text(title, size=13, weight=ft.FontWeight.BOLD, color=TEXT_WHITE), ft.Text(sub, size=11, color=TEXT_MUTED)]), bb]))
    async def _clk(e):
        ref["val"] = not ref["val"]; v = ref["val"]
        bt.value, bt.color = ("✅ روشن" if v else "⭕ خاموش"), ("#10B981" if v else RED_NEON)
        bb.bgcolor, bb.border = ("#06281E" if v else "#26080E"), ft.Border.all(1.5, "#10B981" if v else RED_NEON)
        card.bgcolor, card.border = ("#0C1F1A" if v else "#180A10"), ft.Border.all(1.5, "#10B981" if v else BORDER_ACTIVE)
        r = on_toggle(v)
        if inspect.isawaitable(r): await r
    card.on_click = _clk
    return card, ref

def footer_box():
    return ft.Container(margin=ft.Margin.only(top=6), padding=ft.Padding.symmetric(vertical=8, horizontal=12), border_radius=ft.BorderRadius.all(10), bgcolor=BG_CARD, border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[ft.Text(f"نسخه {APP_VERSION}  |  طراحی و توسعه: ", size=11, color=TEXT_MUTED), ft.Text(CREATOR_ID, size=12, weight=ft.FontWeight.BOLD, color=RED_NEON, selectable=True)]))

async def main(page: ft.Page):
    page.title, page.bgcolor, page.theme_mode, page.scroll, page.rtl = "V3X Selfbot", BG_GALAXY, ft.ThemeMode.DARK, ft.ScrollMode.AUTO, True
    page.padding = ft.Padding.only(top=32, left=10, right=10, bottom=10)

    did = get_device_id()
    clock_cfg = load_json(CLOCK_CFG_FILE, {"enabled": False, "base_first": "", "base_last": "", "style": "bold", "target_field": "first", "sep": "|", "bg_keep_alive": True})
    rec_lock, clk_lock = asyncio.Lock(), asyncio.Lock()

    st = {
        "client": None, "plan": "pro", "my_ids": set(), "phone": "", "hash": None, "need_2fa": False, "bg_started": False,
        "last_clock_min": "", "last_clock_sync_str": "هنوز آپدیت نشده", "last_net_ok": 0.0, "last_rec_ts": 0.0,
        "active_tab": "chats", "chat_filter": "all", "dialogs": [], "dialogs_loading": True, "on_dlg_cb": None,
        "selected_targets": {}, "active_target": "", "recent_messages": [], "reply_to_id": None, "reply_to_preview": "", "reply_chat_id": "",
        "multi_messages": load_json(SAVED_MSGS_FILE, ["سلام!", "چطوری؟", "خوبی؟", "چه خبر؟", "پیام تست V3X"]),
        "multi_rounds": "10", "multi_rate": "10", "multi_delay": "0", "multi_running": False, "multi_status": "آماده ارسال چندتایی",
        "turbo_count": "100", "turbo_rate": "10", "turbo_delay": "0", "turbo_running": False, "turbo_status": "آماده ارسال توربو",
        "anti_lag": True, "reply_hop": False, "entity_cache": {}, "dialog_entities": {},
        "kick_target_id": "", "kick_target_title": "", "kick_has_perm": None, "kick_members_count": 0,
        "kick_cached_cid": "", "kick_cached_members": [], "kick_cached_peers": [],
        "kick_running": False, "kick_status": "یک گپ را از لیست زیر انتخاب کنید",
        "selected_linkdonis": {}, "linkdoni_filter": "all", "add_auto_linkdoni": True,
        "add_target_id": "", "add_target_title": "", "add_target_kind": "group", "add_filter": "all",
        "add_count": "100", "add_delay": "0", "add_turbo_mode": True,
        "add_running": False, "add_status": "لینکدونی‌ها و گپ مقصد را انتخاب کنید",
        "extra_accounts": load_json(EXTRA_ACCS_FILE, []),
        "extra_login_client": None, "extra_login_phone": "", "extra_login_sess": "",
        "extra_login_hash": None, "extra_login_otp_step": False, "extra_login_2fa": False,
    }
    logs = ft.Column(spacing=2, height=75, scroll=ft.ScrollMode.AUTO)
    conn_badge = ft.Text("🟢 متصل", size=12, color="#10B981", weight=ft.FontWeight.W_600)

    def safe_up():
        try: page.update()
        except Exception: pass

    def up_ctrl(c):
        try:
            if getattr(c, "page", None) is not None: c.update()
        except Exception: pass

    def log(txt: str, col: str = TEXT_MUTED):
        if st["turbo_running"] or st["multi_running"] or st["add_running"]: return
        logs.controls.insert(0, ft.Text(f"[{time.strftime('%H:%M:%S')}] {txt}", size=11, color=col))
        del logs.controls[10:]
        up_ctrl(logs) if getattr(logs, "page", None) else safe_up()

    def get_client():
        if st["client"] is None: st["client"] = create_splus_client(SESSION_PATH)
        return st["client"]

    async def get_my_ids(c) -> set[str]:
        if st["my_ids"]: return st["my_ids"]
        for _ in range(3):
            try:
                me = await asyncio.wait_for(c.get_me(), timeout=7.0)
                if me is not None:
                    ids = extract_all_uids(me)
                    if ids:
                        st["my_ids"] = ids
                        return ids
            except Exception:
                await asyncio.sleep(0.2)
        return st["my_ids"]

    async def ensure_online(c, reset: bool = False) -> bool:
        async with rec_lock:
            now = time.monotonic()
            if c.is_connected() and (not reset or (now - st["last_rec_ts"] < 4.0)):
                return True
            try:
                if reset:
                    st["last_rec_ts"] = now
                    try: await asyncio.wait_for(c.disconnect(), timeout=2.5)
                    except Exception: pass
                    await asyncio.sleep(0.3)
                if not c.is_connected():
                    conn_badge.value, conn_badge.color = "🟡 اتصال مجدد...", "#F59E0B"; up_ctrl(conn_badge)
                    await asyncio.wait_for(c.connect(), timeout=10.0); st["last_rec_ts"] = time.monotonic()
                if conn_badge.value != "🟢 متصل":
                    conn_badge.value, conn_badge.color = "🟢 متصل", "#10B981"; up_ctrl(conn_badge)
                st["last_net_ok"] = time.monotonic()
                return True
            except Exception:
                conn_badge.value, conn_badge.color = "🔴 قطع اتصال", RED_NEON; up_ctrl(conn_badge)
                return False

    async def verify_alive(c):
        if st["turbo_running"] or st["multi_running"] or st["kick_running"] or st["add_running"]: return
        if not c.is_connected(): await ensure_online(c, False); return
        if time.monotonic() - st["last_net_ok"] > 45.0:
            try: await asyncio.wait_for(c.get_me(), timeout=5.0); st["last_net_ok"] = time.monotonic()
            except Exception: await ensure_online(c, True)

    async def resolve_peer(c, raw: str):
        k = (raw or "").strip()
        if not k: return None
        if k in st["entity_cache"]: return st["entity_cache"][k]
        p = int(k) if k.lstrip("-").isdigit() else k
        for mn in ("get_input_entity", "get_entity"):
            fn = getattr(c, mn, None)
            if callable(fn):
                try:
                    ent = await asyncio.wait_for(fn(p), timeout=5.0)
                    if ent is not None: st["entity_cache"][k] = ent; return ent
                except Exception: pass
        return p

    async def get_peer_candidates(c, raw_cid: str) -> list:
        cands, seen_ids = [], set()
        def _add(x):
            if x is None: return
            key = id(x) if not isinstance(x, (int, str)) else f"v:{x}"
            if key not in seen_ids:
                seen_ids.add(key); cands.append(x)

        info = st["dialog_entities"].get(raw_cid, {})
        _add(info.get("input"))
        _add(info.get("entity"))
        _add(await resolve_peer(c, raw_cid))

        raw_id = info.get("raw_id")
        if raw_id is not None:
            _add(raw_id)
            _add(await resolve_peer(c, str(raw_id)))

        if raw_cid.startswith("-100") and raw_cid[4:].isdigit():
            pos_id = int(raw_cid[4:])
            _add(pos_id)
            _add(await resolve_peer(c, str(pos_id)))
        elif raw_cid.lstrip("-").isdigit():
            _add(abs(int(raw_cid)))
        _add(raw_cid)
        return cands

    async def get_dialogs_list(c, lim: int = 150) -> list:
        for mn in ("get_dialogs", "iter_dialogs", "get_chats"):
            fn = getattr(c, mn, None)
            if callable(fn):
                try:
                    items = await to_list(fn(limit=lim) if "limit" in inspect.signature(fn).parameters else fn())
                    if items: st["last_net_ok"] = time.monotonic(); return items
                except Exception: pass
        return []

    async def fetch_dialogs(lim: int = 150) -> list[dict]:
        c = get_client()
        st["dialogs_loading"] = True; items = []
        try:
            await ensure_online(c)
            for d in await get_dialogs_list(c, lim):
                ent = getattr(d, "entity", None)
                inp = getattr(d, "input_entity", None)
                cid = getattr(d, "id", None) or (getattr(ent, "id", None) if ent else None) or getattr(d, "chat_id", None)
                if cid is None: continue
                title = getattr(d, "name", None) or getattr(d, "title", None) or (getattr(ent, "title", None) or getattr(ent, "first_name", None) if ent else None) or str(cid)
                cs, iu, ig, ic = str(cid), getattr(d, "is_user", None), getattr(d, "is_group", None), getattr(d, "is_channel", None)
                if inp is not None: st["entity_cache"][cs] = inp
                elif ent is not None: st["entity_cache"][cs] = ent
                st["dialog_entities"][cs] = {"entity": ent, "input": inp, "raw_id": getattr(ent, "id", None) if ent else None}
                kind = "pv" if (iu is True or cs.startswith("u0") or (cs.lstrip("-").isdigit() and int(cs) > 0 and not ig and not ic)) else ("channel" if (cs.startswith("c0") or (ic and (getattr(ent, "broadcast", False) or not getattr(ent, "megagroup", False)) and not ig)) else "group")
                items.append({"id": cs, "title": str(title), "kind": kind})
        except Exception as ex: log(f"خطا در دریافت چت‌ها: {ex}", RED_NEON)
        st["dialogs_loading"], st["dialogs"] = False, items
        cb = st.get("on_dlg_cb")
        if callable(cb): cb()
        return items

    async def get_msgs_list(c, peer, lim: int = 15) -> list:
        for mn in ("get_messages", "iter_messages", "get_history"):
            fn = getattr(c, mn, None)
            if callable(fn):
                try:
                    items = await to_list(fn(peer, limit=lim) if "limit" in inspect.signature(fn).parameters else fn(peer))
                    if items: st["last_net_ok"] = time.monotonic(); return items
                except Exception: pass
        return []

    async def get_msgs_and_users(c, peer, lim: int = 180) -> tuple[list, dict]:
        """دریافت پیام‌ها به همراه جدول کامل آبجکت کاربران (دارای access_hash) از پاسخ سرور."""
        users_map = {}
        msgs = []
        for mn in ("get_messages", "get_history"):
            fn = getattr(c, mn, None)
            if not callable(fn): continue
            try:
                res = fn(peer, limit=lim) if "limit" in inspect.signature(fn).parameters else fn(peer)
                if inspect.isawaitable(res):
                    res = await asyncio.wait_for(res, timeout=10.0)
                if res is None: continue
                raw_users = getattr(res, "users", None) if not isinstance(res, dict) else res.get("users")
                if isinstance(raw_users, list):
                    for u in raw_users:
                        us = extract_uid(u)
                        if us: users_map[us] = u
                msgs = await to_list(res, timeout=10.0)
                if msgs:
                    for m in msgs:
                        snd = getattr(m, "sender", None)
                        if snd is not None:
                            us = extract_uid(snd)
                            if us and us not in users_map:
                                users_map[us] = snd
                    st["last_net_ok"] = time.monotonic()
                    return msgs, users_map
            except Exception:
                continue
        msgs = await get_msgs_list(c, peer, lim)
        for m in msgs:
            snd = getattr(m, "sender", None)
            if snd is not None:
                us = extract_uid(snd)
                if us: users_map[us] = snd
        return msgs, users_map

    async def join_group_by_link(c, link: str) -> tuple[str, object]:
        inv_hash = extract_invite_hash(link)
        if not inv_hash:
            return "ERR", None

        callers = []
        for mn in ("join_chat", "import_chat_invite", "join_channel"):
            fn = getattr(c, mn, None)
            if callable(fn):
                callers.append(lambda f=fn: f(link))
                callers.append(lambda f=fn: f(inv_hash))

        for mn in dir(c):
            if mn.startswith("_"): continue
            low = mn.lower()
            if any(w in low for w in ("join", "import")) and any(w in low for w in ("chat", "channel", "group", "invite")):
                fn = getattr(c, mn, None)
                if callable(fn):
                    callers.append(lambda f=fn: f(link))
                    callers.append(lambda f=fn: f(inv_hash))

        if callable(c):
            try:
                imp_req = getattr(importlib.import_module("splusthon.tl.functions.messages"), "ImportChatInviteRequest", None)
                if imp_req:
                    callers.append(lambda rq=imp_req: c(rq(inv_hash)))
            except Exception: pass
            try:
                jc_req = getattr(importlib.import_module("splusthon.tl.functions.channels"), "JoinChannelRequest", None)
                if jc_req:
                    callers.append(lambda rq=jc_req: c(rq(link)))
                    callers.append(lambda rq=jc_req: c(rq(inv_hash)))
            except Exception: pass

        for caller in callers:
            try:
                res = caller()
                if inspect.isawaitable(res):
                    res = await asyncio.wait_for(res, timeout=8.0)
                st["last_net_ok"] = time.monotonic()
                chat_obj = None
                if res is not None:
                    chats = getattr(res, "chats", None)
                    if isinstance(chats, list) and chats:
                        chat_obj = chats[0]
                    elif getattr(res, "id", None) is not None or getattr(res, "guid", None) is not None:
                        chat_obj = res
                if chat_obj is None:
                    chat_obj = await resolve_peer(c, link) or await resolve_peer(c, inv_hash)
                return "JOINED", chat_obj
            except TypeError:
                continue
            except Exception as ex:
                es = str(ex)
                low = es.lower()
                if any(k in low for k in ("already", "participant", "عضو هستید")):
                    ent = await resolve_peer(c, link) or await resolve_peer(c, inv_hash)
                    return "ALREADY", ent
                m = re.search(r"(?:wait of|flood_wait[_ ]?)(\d+)", low)
                if m:
                    return f"FLOOD:{m.group(1)}", None
                if any(k in low for k in ("expired", "invalid", "banned", "منقضی", "نامعتبر")):
                    return "INVALID", None
        return "ERR", None

    async def mute_and_archive_chat(c, peer_obj):
        if peer_obj is None:
            return
        inp = peer_obj
        for mn in ("get_input_entity", "get_entity"):
            fn = getattr(c, mn, None)
            if callable(fn):
                try:
                    res = await asyncio.wait_for(fn(peer_obj), timeout=4.0)
                    if res is not None:
                        inp = res
                        break
                except Exception: pass

        muted_ok = False
        for mn in ("mute_chat", "mute", "update_notify_settings", "edit_notify_settings"):
            fn = getattr(c, mn, None)
            if callable(fn):
                for args in ((inp,), (inp, True), (inp, 2147483647)):
                    try:
                        r = fn(*args)
                        if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=4.0)
                        muted_ok = True
                        break
                    except Exception: continue
            if muted_ok: break

        if not muted_ok and callable(c):
            try:
                acc_mod = importlib.import_module("splusthon.tl.functions.account")
                typ_mod = importlib.import_module("splusthon.tl.types")
                upd_req = getattr(acc_mod, "UpdateNotifySettingsRequest", None)
                inp_peer = getattr(typ_mod, "InputNotifyPeer", None)
                inp_sett = getattr(typ_mod, "InputPeerNotifySettings", None)
                if upd_req and inp_peer and inp_sett:
                    r = c(upd_req(peer=inp_peer(peer=inp), settings=inp_sett(mute_until=2147483647, silent=True)))
                    if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=4.0)
            except Exception: pass

        arch_ok = False
        for mn in ("archive_chat", "archive", "edit_folder", "move_to_folder"):
            fn = getattr(c, mn, None)
            if callable(fn):
                for args in ((inp,), (inp, 1), (inp, True)):
                    try:
                        r = fn(*args)
                        if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=4.0)
                        arch_ok = True
                        break
                    except Exception: continue
            if arch_ok: break

        if not arch_ok and callable(c):
            for mod_name in ("splusthon.tl.functions.folders", "splusthon.tl.functions.messages"):
                try:
                    f_mod = importlib.import_module(mod_name)
                    typ_mod = importlib.import_module("splusthon.tl.types")
                    epf_req = getattr(f_mod, "EditPeerFoldersRequest", None)
                    ifp_cls = getattr(typ_mod, "InputFolderPeer", None)
                    if epf_req and ifp_cls:
                        r = c(epf_req(folder_peers=[ifp_cls(peer=inp, folder_id=1)]))
                        if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=4.0)
                        break
                except Exception: pass

    async def get_group_members(c, raw_cid: str, my_ids: set[str], msg_fallback_lim: int = 100, fetch_all: bool = False) -> tuple[list, list]:
        if not my_ids:
            raise RuntimeError("شناسه اکانت شما دریافت نشد؛ برای جلوگیری از لفت خوردن عملیات متوقف شد.")
        cands = await get_peer_candidates(c, raw_cid)
        raw_users = []
        max_cap = 2500 if fetch_all else 200

        base_methods = [
            "iter_participants", "get_participants", "iter_members", "get_members",
            "get_chat_members", "get_group_members", "get_channel_members",
            "get_chat_participants", "get_group_info", "get_chat_info", "get_full_chat",
        ]
        dyn_methods = [
            m for m in dir(c)
            if not m.startswith("_") and m not in base_methods
            and any(w in m.lower() for w in ("participant", "member"))
            and any(w in m.lower() for w in ("get", "iter", "list", "fetch"))
        ]

        for p_cand in cands:
            for mn in base_methods + dyn_methods:
                fn = getattr(c, mn, None)
                if not callable(fn): continue
                sig = inspect.signature(fn).parameters
                call_variants = []
                if "limit" in sig:
                    call_variants.append(lambda f=fn, p=p_cand: f(p, limit=max_cap))
                    if max_cap > 200:
                        call_variants.append(lambda f=fn, p=p_cand: f(p, limit=200))
                call_variants.append(lambda f=fn, p=p_cand: f(p))

                for caller in call_variants:
                    try:
                        res = caller()
                        if inspect.isawaitable(res):
                            res = await asyncio.wait_for(res, timeout=12.0)
                        u_list = getattr(res, "users", None) if not isinstance(res, dict) else res.get("users")
                        items = u_list if (isinstance(u_list, list) and u_list) else await to_list(res, timeout=12.0)
                        if items:
                            raw_users.extend(items)
                            break
                    except Exception as ex:
                        if is_perm_denied(str(ex)): raise ex
                if raw_users: break
            if raw_users: break

        if not raw_users and callable(c):
            for p_cand in cands:
                for mp, rname in (
                    ("splusthon.tl.functions.channels", "GetParticipantsRequest"),
                    ("splusthon.tl.functions.channels", "GetFullChannelRequest"),
                    ("splusthon.tl.functions.messages", "GetFullChatRequest"),
                ):
                    try:
                        req_cls = getattr(importlib.import_module(mp), rname, None)
                        if not req_cls: continue
                        if rname == "GetParticipantsRequest":
                            t_mod = importlib.import_module("splusthon.tl.types")
                            for flt_name in ("ChannelParticipantsRecent", "ChannelParticipantsSearch"):
                                flt_cls = getattr(t_mod, flt_name, None)
                                if not flt_cls: continue
                                flt_obj = flt_cls("") if "Search" in flt_name else flt_cls()
                                offset = 0
                                while offset < max_cap:
                                    res = await asyncio.wait_for(c(req_cls(p_cand, flt_obj, offset, 200, 0)), timeout=10.0)
                                    u_list = getattr(res, "users", None)
                                    items = u_list if (isinstance(u_list, list) and u_list) else await to_list(res)
                                    if not items: break
                                    raw_users.extend(items)
                                    if len(items) < 180 or not fetch_all: break
                                    offset += len(items)
                                if raw_users: break
                        elif rname == "GetFullChatRequest" and isinstance(p_cand, int):
                            res = await asyncio.wait_for(c(req_cls(abs(p_cand))), timeout=10.0)
                            u_list = getattr(res, "users", None)
                            items = u_list if (isinstance(u_list, list) and u_list) else await to_list(res)
                            if items: raw_users.extend(items)
                        else:
                            res = await asyncio.wait_for(c(req_cls(p_cand)), timeout=10.0)
                            u_list = getattr(res, "users", None)
                            items = u_list if (isinstance(u_list, list) and u_list) else await to_list(res)
                            if items: raw_users.extend(items)
                        if raw_users: break
                    except Exception as ex:
                        if is_perm_denied(str(ex)): raise ex
                if raw_users: break

        info = st["dialog_entities"].get(raw_cid, {})
        raw_gid = str(info.get("raw_id") or "")
        pos_gid = raw_cid[4:] if (raw_cid.startswith("-100") and raw_cid[4:].isdigit()) else ""
        skip_ids = set(my_ids) | {raw_cid, raw_gid, pos_gid, "0", "-1"}

        members, seen = [], set()
        for u in raw_users:
            if is_self_obj(u, my_ids): continue
            u_ids = extract_all_uids(u)
            if not u_ids or (u_ids & skip_ids) or (u_ids & seen): continue
            part = getattr(u, "participant", None) if not isinstance(u, dict) else None
            if part and (getattr(part, "is_creator", False) or "creator" in type(part).__name__.lower()):
                continue
            seen.update(u_ids)
            user_obj = (getattr(u, "user", None) or u) if not isinstance(u, dict) else u
            members.append(user_obj)

        if not members:
            for p_cand in cands:
                recent, u_map = await get_msgs_and_users(c, p_cand, msg_fallback_lim)
                if not recent and not u_map: continue
                for m in recent:
                    if getattr(m, "post", False) or getattr(m, "out", False): continue
                    snd = getattr(m, "sender", None)
                    uid_str = extract_uid(snd) or extract_uid(getattr(m, "sender_id", None)) or extract_uid(getattr(m, "from_id", None))
                    if not uid_str or uid_str in skip_ids or uid_str in seen: continue
                    full_u = u_map.get(uid_str) or snd
                    if full_u is not None and is_self_obj(full_u, my_ids): continue
                    seen.add(uid_str)
                    members.append(full_u if full_u is not None else (int(uid_str) if uid_str.isdigit() else uid_str))
                if members: break

        return members, cands

    async def harvest_fast_pool(c, target_cid: str, my_ids: set[str], max_needed: int = 100, priority_cids: list | None = None, linkdoni_cids: set | None = None, status_box: dict | None = None) -> list:
        """استخراج سریع کاربران دارای آبجکت کامل و access_hash برای جلوگیری از لگ و خطای رد شدن."""
        if not st["dialogs"]:
            await fetch_dialogs(150)

        hist_map = load_json(ADD_HISTORY_FILE, {})
        prev_tried = set(str(x) for x in hist_map.get(target_cid, []))
        skip_cids = set(linkdoni_cids or set()) | {target_cid}
        exclude_ids = set(my_ids) | prev_tried | skip_cids | {"0", "-1"}

        try:
            existing_members, _ = await get_group_members(c, target_cid, my_ids, msg_fallback_lim=150, fetch_all=True)
            for em in existing_members:
                exclude_ids.update(extract_all_uids(em))
        except Exception:
            pass

        prio_set = set(str(x) for x in (priority_cids or []) if str(x) not in skip_cids)
        prio_groups = [d for d in st["dialogs"] if d["id"] in prio_set]
        other_groups = [d for d in st["dialogs"] if d["kind"] == "group" and d["id"] not in skip_cids and d["id"] not in prio_set]
        random.shuffle(other_groups)
        ordered_groups = prio_groups + other_groups

        harvested = []
        seen_uids = set(exclude_ids)
        scan_goal = max(120, int(max_needed * 2.2))

        for g_idx, grp in enumerate(ordered_groups):
            if not st["add_running"] or len(harvested) >= scan_goal:
                break
            src_cid = grp["id"]
            if status_box is not None:
                status_box["text"] = f"🔍 اسکن سریع گپ {g_idx + 1}/{len(ordered_groups)} | آماده اد: {len(harvested)} نفر..."

            cands = await get_peer_candidates(c, src_cid)
            for p_cand in cands[:1]:
                try:
                    msgs, u_map = await get_msgs_and_users(c, p_cand, 200)
                    # اولویت با کاربرانی که آبجکت کامل (دارای access_hash) دارند
                    for m in msgs:
                        if getattr(m, "post", False) or getattr(m, "out", False): continue
                        snd = getattr(m, "sender", None)
                        uid_str = extract_uid(snd) or extract_uid(getattr(m, "sender_id", None)) or extract_uid(getattr(m, "from_id", None))
                        if not uid_str or uid_str in seen_uids: continue
                        full_u = u_map.get(uid_str) or snd
                        if full_u is None or is_self_obj(full_u, my_ids) or is_invalid_user_obj(full_u):
                            continue
                        seen_uids.add(uid_str)
                        harvested.append(full_u)
                        if len(harvested) >= scan_goal: break

                    if len(harvested) < scan_goal:
                        for uid_str, u_obj in u_map.items():
                            if uid_str in seen_uids or is_self_obj(u_obj, my_ids) or is_invalid_user_obj(u_obj):
                                continue
                            seen_uids.add(uid_str)
                            harvested.append(u_obj)
                            if len(harvested) >= scan_goal: break
                except Exception:
                    pass

            if len(harvested) < scan_goal and st["add_running"]:
                try:
                    src_members, _ = await get_group_members(c, src_cid, my_ids, msg_fallback_lim=40, fetch_all=False)
                    for sm in src_members:
                        if isinstance(sm, (int, str)) or is_self_obj(sm, my_ids) or is_invalid_user_obj(sm):
                            continue
                        u_ids = extract_all_uids(sm)
                        if not u_ids or (u_ids & seen_uids): continue
                        seen_uids.update(u_ids)
                        harvested.append(sm)
                        if len(harvested) >= scan_goal: break
                except Exception:
                    pass

        return harvested

    async def _call_send(fn, peer, txt: str, rep=None):
        if rep is not None:
            for kw in ("reply_to", "reply_to_msg_id", "reply_to_message_id"):
                try:
                    r = fn(peer, txt, **{kw: rep})
                    return await asyncio.wait_for(r, timeout=4.5) if inspect.isawaitable(r) else r
                except TypeError: continue
        r = fn(peer, txt)
        return await asyncio.wait_for(r, timeout=4.5) if inspect.isawaitable(r) else r

    async def send_pipeline_msg(c, peer, raw_t: str, text: str, rep=None, rpool: list | None = None, flood_box: list | None = None) -> bool:
        sfn = getattr(c, "send_message", None) or getattr(c, "send_text", None)
        if not callable(sfn): return False
        exact_text = (text or "").strip()
        if not exact_text: return False
        eff_rep = random.choice(rpool) if (rep is None and rpool and random.random() < 0.5) else rep
        for att in range(1, 3):
            try:
                if not c.is_connected():
                    await ensure_online(c, False)
                    peer = await resolve_peer(c, raw_t)
                await _call_send(sfn, peer, exact_text, eff_rep)
                st["last_net_ok"] = time.monotonic()
                return True
            except Exception as ex:
                w = getattr(ex, "seconds", None) or (int(m.group(1)) if (m := re.search(r"(?:wait of|flood_wait[_ ]?)(\d+)", str(ex).lower())) else None)
                if w:
                    slp = min(int(w) + 1, 15)
                    if flood_box is not None: flood_box[0] = slp
                    await asyncio.sleep(slp)
                    if flood_box is not None: flood_box[0] = 0
                    continue
                if att == 1:
                    st["entity_cache"].pop((raw_t or "").strip(), None)
                    peer = await resolve_peer(c, raw_t)
                    await asyncio.sleep(0.08)
        return False

    async def sync_clock(c, force: bool = False):
        if not clock_cfg.get("enabled"): return
        now_m = datetime.datetime.now(TEHRAN_TZ).strftime("%H:%M")
        if (not force and st["last_clock_min"] == now_m) or clk_lock.locked(): return
        async with clk_lock:
            for att in (1, 2):
                try:
                    await verify_alive(c)
                    if not clock_cfg.get("base_first"):
                        me = await asyncio.wait_for(c.get_me(), timeout=7.0)
                        clock_cfg["base_first"], clock_cfg["base_last"] = strip_clock(getattr(me, "first_name", "") or ""), strip_clock(getattr(me, "last_name", "") or "")
                        save_json(CLOCK_CFG_FILE, clock_cfg)
                    clk, sep, bf, bl = format_clock(clock_cfg.get("style", "bold")), clock_cfg.get("sep", "|"), clock_cfg.get("base_first", ""), clock_cfg.get("base_last", "")
                    nf, nl = (bf, f"{bl} {sep} {clk}".strip() if bl else clk) if clock_cfg.get("target_field") == "last" else (f"{bf} {sep} {clk}".strip() if bf else clk, bl)
                    await apply_profile_name(c, nf, nl)
                    st["last_clock_min"], st["last_clock_sync_str"], st["last_net_ok"] = now_m, datetime.datetime.now(TEHRAN_TZ).strftime("%H:%M:%S"), time.monotonic()
                    log(f"⏰ ساعت آپدیت شد: {nf} {nl}".strip(), RED_LIGHT); return
                except Exception as ex:
                    if att == 1 and not (st["turbo_running"] or st["multi_running"] or st["kick_running"] or st["add_running"]): await ensure_online(c, True)
                    else: log(f"خطای ساعت: {ex}", RED_NEON)

    async def start_bg(c):
        if st["bg_started"]: return
        st["bg_started"] = True
        async def _tick(r, w):
            try: await asyncio.wait_for(r.read(256), timeout=1.0); w.write(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nOK"); await w.drain(); w.close()
            except Exception: pass
            if clock_cfg.get("enabled"): asyncio.create_task(sync_clock(c, False))
        try: await asyncio.start_server(_tick, "127.0.0.1", 48392)
        except Exception: pass
        async def _loop():
            while st["client"] is not None:
                try:
                    if clock_cfg.get("enabled"): await sync_clock(c, False)
                except Exception: pass
                await asyncio.sleep(max(1.5, 60.2 - datetime.datetime.now(TEHRAN_TZ).second) if clock_cfg.get("enabled") else 5.0)
        asyncio.create_task(_loop())

    def show_update(msg: str, url: str):
        page.controls.clear()
        ub, st_t = ft.TextField(label="آدرس سایت رسمی", value=url or WEBSITE_URL, read_only=True, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE), ft.Text("", size=12, color="#10B981")
        async def _dl(e):
            try:
                if hasattr(page, "launch_url"):
                    r = page.launch_url(url or WEBSITE_URL)
                    if inspect.isawaitable(r): await r
                if hasattr(ft, "Clipboard"): await ft.Clipboard().set(url or WEBSITE_URL)
                st_t.value = "لینک کپی شد ✅"
            except Exception: st_t.value = "لینک بالا را کپی کنید."
            safe_up()
        b, _ = make_btn("🌐 ورود به سایت و دانلود نسخه جدید", _dl, height=46)
        page.add(ft.Container(bgcolor=BG_CARD, padding=18, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.5, RED_NEON), content=ft.Column(spacing=12, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("⚠️ این نسخه غیرفعال شده است", size=19, weight=ft.FontWeight.BOLD, color=RED_NEON), ft.Text(msg, size=13, color=TEXT_WHITE), ub, b, st_t])), footer_box()); safe_up()

    async def after_lic():
        try:
            c = get_client(); await c.connect(); boost_sqlite_session(c, SESSION_PATH); st["last_net_ok"] = time.monotonic()
            if await c.is_user_authorized():
                await get_my_ids(c)
                await start_bg(c); show_dashboard(); return
        except Exception: pass
        show_phone()

    def show_license(msg: str = ""):
        page.controls.clear()
        inf = ft.Text(msg, size=13, color="#F59E0B", selectable=True)
        db = ft.TextField(label="شناسه سخت‌افزاری دستگاه", value=did, read_only=True, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)
        kb = ft.TextField(label="کلید لایسنس (پرو یا آلترا)", value=str(load_json(LIC_FILE, {}).get("key", "")).strip(), hint_text="V3X-XXXX-XXXX", text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
        async def _cp(e):
            try:
                if hasattr(ft, "Clipboard"): await ft.Clipboard().set(did)
                inf.value, inf.color = "شناسه دستگاه کپی شد ✅", "#10B981"
            except Exception: inf.value, inf.color = "متن را انتخاب و کپی کنید.", "#F59E0B"
            safe_up()
        async def _vf(e):
            btn.disabled = True; inf.value, inf.color = "در حال بررسی لایسنس...", RED_LIGHT; safe_up()
            s, m, ck, u, plan = await check_license(kb.value or "", did); btn.disabled = False
            if s == "OUTDATED": show_update(m, u); return
            if s != "OK": inf.value, inf.color = f"❌ {m}", RED_NEON; safe_up(); return
            st["plan"] = plan
            save_json(LIC_FILE, {"key": ck, "plan": plan}); await after_lic()
        btn, _ = make_btn("بررسی لایسنس و ورود", _vf, height=46)
        cb, _ = make_btn("📋 کپی شناسه دستگاه", _cp, color=RED_LIGHT, kind="outlined")
        page.add(ft.Container(bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.2, BORDER_ACTIVE), content=ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("V3X SELFBOT", size=22, weight=ft.FontWeight.BOLD, color=RED_NEON), ft.Text(f"نسخه {APP_VERSION} | تشخیص خودکار پرو و آلترا", size=12, color=TEXT_MUTED), db, cb, kb, btn, inf])), footer_box()); safe_up()

    def show_phone(msg: str = ""):
        page.controls.clear()
        inf = ft.Text(msg, size=13, color="#F59E0B", selectable=True)
        pb = ft.TextField(label="شماره موبایل سروش‌پلاس", hint_text="09123456789", keyboard_type=ft.KeyboardType.PHONE, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
        async def _otp(e):
            fmts = normalize_phone_formats(pb.value or "")
            if not fmts: inf.value, inf.color = "شماره موبایل معتبر وارد کنید.", RED_NEON; safe_up(); return
            btn.disabled = True; inf.value, inf.color = "در حال ارسال کد تایید...", RED_LIGHT; safe_up()
            try:
                c = get_client()
                if not c.is_connected(): await c.connect()
                res, used, err = None, fmts[0], None
                for fmt in fmts:
                    try: res = await c.send_code_request(fmt); used, err = fmt, None; break
                    except Exception as ex: err = ex
                if err: raise err
                st["phone"], st["hash"], st["need_2fa"] = used, getattr(res, "phone_code_hash", None), False
                btn.disabled = False; show_otp()
            except Exception as ex: btn.disabled = False; inf.value, inf.color = f"خطا: {ex}", RED_NEON; safe_up()
        btn, _ = make_btn("ارسال کد تایید", _otp, height=46)
        page.add(ft.Container(bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.2, BORDER_ACTIVE), content=ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("ورود به سروش‌پلاس", size=19, weight=ft.FontWeight.BOLD, color=RED_NEON), pb, btn, inf])), footer_box()); safe_up()

    def show_otp():
        page.controls.clear()
        inf = ft.Text(f"کد تایید به {st['phone']} ارسال شد.", size=13, color=RED_LIGHT)
        cb = ft.TextField(label="کد تایید", hint_text="12345", keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
        pw = ft.TextField(label="رمز دومرحله‌ای", password=True, can_reveal_password=True, visible=st["need_2fa"], text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
        async def _cf(e):
            code, pwd = (cb.value or "").strip(), (pw.value or "").strip()
            if not st["need_2fa"] and len(code) < 4: inf.value, inf.color = "کد تایید را کامل وارد کنید.", RED_NEON; safe_up(); return
            btn.disabled = True; inf.value, inf.color = "در حال ورود...", RED_LIGHT; safe_up()
            try:
                c = get_client()
                if st["need_2fa"]: await c.sign_in(password=pwd)
                else:
                    try: await (c.sign_in(phone=st["phone"], code=code, phone_code_hash=st["hash"]) if st["hash"] else c.sign_in(st["phone"], code))
                    except TypeError: await c.sign_in(st["phone"], code)
                btn.disabled = False; boost_sqlite_session(c, SESSION_PATH); await get_my_ids(c); await start_bg(c); show_dashboard()
            except Exception as ex:
                btn.disabled = False
                if "password" in str(ex).lower() or "2fa" in str(ex).lower(): st["need_2fa"], pw.visible = True, True; inf.value, inf.color = "رمز دومرحله‌ای را وارد کنید.", "#F59E0B"
                else: inf.value, inf.color = f"خطا: {ex}", RED_NEON
                safe_up()
        async def _bk(e): show_phone()
        btn, _ = make_btn("تایید و ورود", _cf, height=46); chg, _ = make_btn("تغییر شماره", _bk, color=TEXT_MUTED, kind="text")
        page.add(ft.Container(bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.2, BORDER_ACTIVE), content=ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("تایید کد", size=19, weight=ft.FontWeight.BOLD, color=RED_NEON), cb, pw, btn, chg, inf])), footer_box()); safe_up()

    def show_dashboard():
        page.controls.clear(); c = get_client()
        is_ultra = (st.get("plan") == "ultra")
        if not is_ultra and st["active_tab"] in ("kick", "add_mem"):
            st["active_tab"] = "chats"
        plan_title = "👑 V3X Ultra" if is_ultra else "⚡ V3X Pro"
        log(f"سلف‌بات {'آلترا' if is_ultra else 'پرو'} با موفقیت متصل شد ✅", "#10B981")
        body_host = ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

        async def fetch_msgs(raw: str, lim: int = 15) -> list[dict]:
            msgs, tgt = [], (raw or "").strip()
            if not tgt: return msgs
            try:
                await ensure_online(c)
                for m in await get_msgs_list(c, await resolve_peer(c, tgt), lim):
                    mid = getattr(m, "id", None) or getattr(m, "message_id", None)
                    if mid is None: continue
                    txt = (getattr(m, "raw_text", None) or getattr(m, "text", None) or getattr(m, "message", None) or getattr(m, "caption", None) or ("[رسانه / فایل]" if getattr(m, "media", None) else "")).strip()
                    if not txt: continue
                    snd = getattr(m, "sender", None)
                    sn = getattr(snd, "first_name", None) or getattr(snd, "title", None) or ("شما" if getattr(m, "out", False) else str(getattr(m, "sender_id", "کاربر")))
                    msgs.append({"id": mid, "sender": str(sn), "text": txt})
            except Exception as ex: log(f"خطا در دریافت پیام‌ها: {ex}", RED_NEON)
            return msgs

        def set_tgt(v: str):
            val = (v or "").strip()
            if st["reply_chat_id"] and st["reply_chat_id"] != val: st.update({"reply_to_id": None, "reply_to_preview": "", "reply_chat_id": ""})
            st["active_target"] = val

        def rep_banner(on_clr=None):
            if st["reply_to_id"] is None: return ft.Container(visible=False)
            async def _clr(e):
                st.update({"reply_to_id": None, "reply_to_preview": "", "reply_chat_id": ""})
                if on_clr: on_clr()
                safe_up()
            cb, _ = make_btn("✖️", _clr, color=RED_NEON, kind="text")
            return ft.Container(padding=ft.Padding.symmetric(horizontal=10, vertical=5), border_radius=ft.BorderRadius.all(8), bgcolor=BG_INPUT, border=ft.Border.all(1, RED_LIGHT), content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text(f"↩️ ریپلای #{st['reply_to_id']}: {st['reply_to_preview'][:35]}", size=12, color=RED_LIGHT, expand=True), cb]))

        # ==========================================
        # تب ۱: چت‌ها
        # ==========================================
        def build_chats():
            tb = ft.TextField(label="آیدی یا شناسه چت", value=st["active_target"], text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, on_change=lambda e: set_tgt(e.control.value or ""))
            cc, mc = ft.Column(spacing=6, height=160, scroll=ft.ScrollMode.AUTO), ft.Column(spacing=6, height=175, scroll=ft.ScrollMode.AUTO)
            cl = ft.Text(f"چت‌های انتخاب‌شده: {len(st['selected_targets'])}", size=12, color=RED_LIGHT)
            rh = ft.Column(controls=[rep_banner(lambda: draw_m())])

            async def _pick_m(e, i, t: str):
                st.update({"reply_to_id": i, "reply_to_preview": t, "reply_chat_id": st["active_target"]})
                rh.controls = [rep_banner(draw_m)]; draw_m(); log(f"پیام #{i} برای ریپلای انتخاب شد ↩️", RED_LIGHT)

            def draw_m():
                mc.controls.clear()
                if not st["recent_messages"]: mc.controls.append(ft.Text("پیامی بارگذاری نشده است. روی یک چت بزنید.", size=12, color=TEXT_MUTED)); return
                for m in st["recent_messages"]:
                    mid, sel = m["id"], st["reply_to_id"] == m["id"]
                    mc.controls.append(ft.Container(padding=ft.Padding.all(8), border_radius=ft.BorderRadius.all(8), ink=True, bgcolor="#1C0A10" if sel else BG_INPUT, border=ft.Border.all(1.5 if sel else 1, RED_NEON if sel else BORDER_CRIMSON), on_click=bind_async(_pick_m, mid, m["text"]), content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Column(spacing=2, expand=True, controls=[ft.Text(f"{m['sender']} (#{mid})", size=11, color=RED_LIGHT), ft.Text(m["text"], size=12, color=TEXT_WHITE, max_lines=2)]), ft.Text("✅" if sel else "ریپلای", size=11, color=RED_NEON if sel else TEXT_MUTED)])))

            async def _clk_c(e, cid: str, title: str):
                set_tgt(cid); tb.value = cid
                if cid in st["selected_targets"]: del st["selected_targets"][cid]
                else: st["selected_targets"][cid] = title
                cl.value = f"چت‌های انتخاب‌شده: {len(st['selected_targets'])}"; rh.controls = [rep_banner(draw_m)]; draw_c(); safe_up()
                st["recent_messages"] = await fetch_msgs(cid, 15); draw_m(); safe_up()

            def draw_c():
                cc.controls.clear(); flt = st["chat_filter"]
                lst = st["dialogs"] if flt == "all" else [x for x in st["dialogs"] if (x["kind"] == "pv" if flt == "pv" else x["kind"] in ("group", "channel"))]
                if not lst: cc.controls.append(ft.Text("⏳ در حال دریافت لیست چت‌ها..." if st["dialogs_loading"] else "چتی یافت نشد. بروزرسانی را بزنید.", size=12, color=TEXT_MUTED)); return
                for it in lst:
                    cid, title = it["id"], it["title"]; sel = cid in st["selected_targets"] or st["active_target"] == cid
                    bdg = "👤 پی‌وی" if it["kind"] == "pv" else ("📢 کانال" if it["kind"] == "channel" else "👥 گپ")
                    cc.controls.append(ft.Container(padding=ft.Padding.all(8), border_radius=ft.BorderRadius.all(9), ink=True, bgcolor="#1C0A10" if sel else BG_INPUT, border=ft.Border.all(1.5 if sel else 1, RED_NEON if sel else BORDER_CRIMSON), on_click=bind_async(_clk_c, cid, title), content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Column(spacing=1, expand=True, controls=[ft.Text(title, size=13, weight=ft.FontWeight.W_600, color=TEXT_WHITE), ft.Text(f"{bdg} | {cid}", size=11, color=TEXT_MUTED)]), ft.Text("✅" if sel else "انتخاب", size=12, color=RED_NEON if sel else "#64748B")])))

            async def _flt(e, m: str):
                st["chat_filter"] = m
                fa.bgcolor, fp.bgcolor, fg.bgcolor = (RED_PRIMARY if m == "all" else BG_INPUT), (RED_PRIMARY if m == "pv" else BG_INPUT), (RED_PRIMARY if m == "group" else BG_INPUT)
                draw_c(); safe_up()
            async def _rel(e): log("در حال دریافت چت‌ها...", RED_LIGHT); r = await fetch_dialogs(150); draw_c(); log(f"{len(r)} چت بارگذاری شد ✅", "#10B981")
            async def _lm(e):
                t = (tb.value or st["active_target"] or "").strip()
                if not t: log("ابتدا چت را انتخاب کنید.", RED_NEON); return
                set_tgt(t); st["recent_messages"] = await fetch_msgs(t, 15); draw_m(); log(f"{len(st['recent_messages'])} پیام دریافت شد ✅", "#10B981")
            async def _clr_all(e):
                st["selected_targets"].clear(); set_tgt(""); st["recent_messages"].clear(); tb.value = ""; cl.value = "چت‌های انتخاب‌شده: 0"; rh.controls = [rep_banner(draw_m)]; draw_c(); draw_m(); safe_up()

            st["on_dlg_cb"] = lambda: (draw_c(), safe_up())
            fa, _ = make_btn("همه", bind_async(_flt, "all"), bgcolor=RED_PRIMARY if st["chat_filter"] == "all" else BG_INPUT, height=34, expand=True)
            fp, _ = make_btn("👤 پی‌وی", bind_async(_flt, "pv"), bgcolor=RED_PRIMARY if st["chat_filter"] == "pv" else BG_INPUT, height=34, expand=True)
            fg, _ = make_btn("👥 گپ‌ها", bind_async(_flt, "group"), bgcolor=RED_PRIMARY if st["chat_filter"] == "group" else BG_INPUT, height=34, expand=True)
            rb, _ = make_btn("🔄 بروزرسانی چت‌ها", _rel, height=38, expand=True); lb, _ = make_btn("📜 پیام‌های اخیر", _lm, bgcolor=RED_DARK, height=38, expand=True); cb, _ = make_btn("پاک کردن", _clr_all, color=RED_NEON, kind="text")
            draw_c(); draw_m()
            return ft.Column(spacing=8, controls=[
                ft.Container(bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=8, controls=[ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text("💬 انتخاب پی‌وی یا گپ", size=15, weight=ft.FontWeight.BOLD), cb]), tb, ft.Row(spacing=6, controls=[rb, lb]), ft.Row(spacing=6, controls=[fa, fp, fg]), cl, cc])),
                ft.Container(bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=6, controls=[ft.Text("📜 پیام‌های اخیر (برای ریپلای لمس کنید)", size=13, color=RED_LIGHT), rh, mc])),
            ])

        # ==========================================
        # تب ۲: ارسال چندتایی
        # ==========================================
        def build_multi():
            tb = ft.TextField(label="مقصد ارسال", value=st["active_target"], text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, on_change=lambda e: set_tgt(e.control.value or ""))
            mc, mr = make_toggle("ارسال همزمان به چت‌های تیک‌خورده", f"انتخاب‌شده: {len(st['selected_targets'])} چت", len(st["selected_targets"]) > 1, lambda v: safe_up())
            al_c, al_r = make_toggle("⚡ موتور ضدهنگ در پی‌وی شلوغ (Pipeline)", "کانال‌های موازی مستقل بدون انتظار برای پیام‌های معلق طرف مقابل", st["anti_lag"], lambda v: (st.update({"anti_lag": v}), safe_up()))
            rh_c, rh_r = make_toggle("↩️ پرش خودکار ریپلای (بدون تغییر در متن)", "ارسال دقیق متن شما به عنوان ریپلای روی پیام‌های اخیر", st["reply_hop"], lambda v: (st.update({"reply_hop": v}), safe_up()))
            ni, sl = ft.TextField(label="متن پیام جدید", bgcolor=BG_INPUT, border_color=BORDER_CRIMSON), ft.Text("", size=12, color="#F59E0B", weight=ft.FontWeight.W_600)

            def calc_sum():
                rv = max(1, int(ri.value or 1)) if (ri.value or "").isdigit() else 1
                rt = max(1, min(25, int(rti.value or 10))) if (rti.value or "").isdigit() else 10
                try: dl = max(0.0, float(di.value or 0))
                except ValueError: dl = 0.0
                tot = rv * (len(st["selected_targets"]) if (mr["val"] and st["selected_targets"]) else 1) * len(st["multi_messages"])
                sl.value = f"📊 مجموع: {tot} پیام | " + (f"هر {dl:g}ث، {rt} کانال" if dl > 0 else f"حداکثر سرعت ({rt} کانال موازی)")

            def _cfg(e):
                st.update({"multi_rounds": ri.value or "10", "multi_rate": rti.value or "10", "multi_delay": di.value or "0"}); calc_sum(); up_ctrl(sl)

            ri = ft.TextField(label="تعداد دور", value=st["multi_rounds"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, expand=True, on_change=_cfg)
            rti = ft.TextField(label="کانال همزمان", value=st["multi_rate"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE, expand=True, on_change=_cfg)
            di = ft.TextField(label="تاخیر (0=فوری)", value=st["multi_delay"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, expand=True, on_change=_cfg)
            stat, icol = ft.Text(st["multi_status"], size=12, color="#10B981" if st["multi_running"] else TEXT_MUTED), ft.Column(spacing=5)

            async def _del(e, i: int):
                if 0 <= i < len(st["multi_messages"]): st["multi_messages"].pop(i); draw_it(); calc_sum(); safe_up()
            def draw_it():
                icol.controls.clear()
                for idx, txt in enumerate(st["multi_messages"]):
                    db, _ = make_btn("حذف", bind_async(_del, idx), color=RED_NEON, kind="text")
                    icol.controls.append(ft.Container(padding=ft.Padding.symmetric(horizontal=8, vertical=4), border_radius=ft.BorderRadius.all(8), bgcolor=BG_INPUT, border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text(f"{idx+1}. {txt}", size=12, expand=True), db])))
            def set_ms(t: str, col: str = "#10B981"):
                st["multi_status"] = t; stat.value, stat.color = t, col; up_ctrl(stat)

            async def run_m():
                rounds = max(1, int(st["multi_rounds"] or 1)) if (st["multi_rounds"] or "").isdigit() else 1
                rate = max(1, min(25, int(st["multi_rate"] or 10))) if (st["multi_rate"] or "").isdigit() else 10
                try: dly = max(0.0, float(st["multi_delay"] or 0.0))
                except ValueError: dly = 0.0
                use_al, use_rh = bool(al_r["val"]), bool(rh_r["val"])
                rpool = [m["id"] for m in st["recent_messages"][:10] if m.get("id") is not None] if use_rh else None
                tgts = list(st["selected_targets"].keys()) if (mr["val"] and st["selected_targets"]) else ([(tb.value or "").strip()] if (tb.value or "").strip() else [])
                msgs = list(st["multi_messages"])
                if not tgts or not msgs:
                    st["multi_running"] = False; ml.value, mb.bgcolor = "🚀 شروع ارسال چندتایی", RED_PRIMARY; up_ctrl(mb); return

                n_t, n_m = len(tgts), len(msgs)
                total = rounds * n_t * n_m
                box = {"idx": 0, "done": 0, "fail": 0}
                flood_box = [0]
                t0 = time.monotonic()

                try:
                    boost_sqlite_session(c, SESSION_PATH)
                    await ensure_online(c, False)
                    peers = {t: await resolve_peer(c, t) for t in tgts}
                    reps = {t: (st["reply_to_id"] if st["reply_chat_id"] == t else None) for t in tgts}

                    async def _ui_ticker():
                        while st["multi_running"]:
                            await asyncio.sleep(0.55)
                            if not st["multi_running"]: break
                            if flood_box[0] > 0:
                                set_ms(f"⏳ مکث سرور ({flood_box[0]}ث) | ارسال شده: {box['done']}/{total}", "#F59E0B")
                            else:
                                rps = box["done"] / max(0.1, time.monotonic() - t0)
                                set_ms(f"⚡ روان و فعال: {box['done']}/{total} | سرعت: {rps:.1f}/ث", "#10B981")

                    async def _worker(wid: int):
                        if use_al and dly == 0: await asyncio.sleep(wid * 0.03)
                        while st["multi_running"]:
                            i = box["idx"]
                            if i >= total: break
                            box["idx"] = i + 1
                            rem = i % (n_t * n_m)
                            rt = tgts[rem // n_m]
                            tx = msgs[rem % n_m]
                            ok = await send_pipeline_msg(c, peers[rt], rt, tx, reps[rt], rpool if n_t == 1 else None, flood_box)
                            if ok: box["done"] += 1
                            else: box["fail"] += 1
                            if dly > 0 and box["idx"] < total and st["multi_running"]:
                                await asyncio.sleep(dly)
                            else:
                                await asyncio.sleep(0.005)

                    tk = asyncio.create_task(_ui_ticker())
                    workers_cnt = min(rate, total) if use_al else min(4, total)
                    await asyncio.gather(*(_worker(w) for w in range(workers_cnt)))
                    was_running = st["multi_running"]
                    st["multi_running"] = False
                    tk.cancel()
                    set_ms(f"✅ پایان ارسال: {box['done']}/{total}" if was_running else f"⛔ متوقف شد: {box['done']}/{total}", "#10B981" if was_running else "#F59E0B")
                except Exception as ex:
                    set_ms(f"❌ خطا: {ex}", RED_NEON)
                finally:
                    st["multi_running"] = False; ml.value, mb.bgcolor = "🚀 شروع ارسال چندتایی", RED_PRIMARY; up_ctrl(mb)

            async def _tog(e):
                if st["multi_running"]: st["multi_running"] = False; set_ms("⏳ در حال توقف فوری...", "#F59E0B"); return
                st.update({"multi_rounds": ri.value or "10", "multi_rate": rti.value or "10", "multi_delay": di.value or "0", "multi_running": True})
                ml.value, mb.bgcolor = "⛔ توقف ارسال", RED_DARK; up_ctrl(mb); asyncio.create_task(run_m())
            async def _add(e):
                v = (ni.value or "").strip()
                if v: st["multi_messages"].append(v); ni.value = ""; draw_it(); calc_sum(); safe_up()
            async def _sav(e): save_json(SAVED_MSGS_FILE, st["multi_messages"]); log("ذخیره شد ✅", "#10B981")

            ab, _ = make_btn("➕ افزودن", _add, height=38, expand=True); sb, _ = make_btn("💾 ذخیره", _sav, bgcolor=RED_DARK, height=38, expand=True)
            mb, ml = make_btn("⛔ توقف ارسال" if st["multi_running"] else "🚀 شروع ارسال چندتایی", _tog, bgcolor=RED_DARK if st["multi_running"] else RED_PRIMARY, height=44)
            draw_it(); calc_sum()
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("📨 ارسال چندتایی پرسرعت", size=15, weight=ft.FontWeight.BOLD), rep_banner(), tb, mc, ni, ft.Row(spacing=6, controls=[ab, sb]), icol, ft.Row(spacing=5, controls=[ri, rti, di]), sl, al_c, rh_c, mb, stat]))

        # ==========================================
        # تب ۳: ارسال توربو
        # ==========================================
        def build_turbo():
            tb = ft.TextField(label="آیدی یا شناسه مقصد", value=st["active_target"], text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, on_change=lambda e: set_tgt(e.control.value or ""))
            mi = ft.TextField(label="متن پیام توربو", bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)
            al_c, al_r = make_toggle("⚡ موتور ضدهنگ در پی‌وی شلوغ (Pipeline)", "کانال‌های موازی مستقل بدون انتظار برای پیام‌های معلق طرف مقابل", st["anti_lag"], lambda v: (st.update({"anti_lag": v}), safe_up()))
            rh_c, rh_r = make_toggle("↩️ پرش خودکار ریپلای (بدون تغییر در متن)", "ارسال دقیق متن شما به عنوان ریپلای روی پیام‌های اخیر", st["reply_hop"], lambda v: (st.update({"reply_hop": v}), safe_up()))
            def _cfg(e): st.update({"turbo_count": ci.value or "100", "turbo_rate": tri.value or "10", "turbo_delay": di.value or "0"})
            ci = ft.TextField(label="تعداد کل", value=st["turbo_count"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, expand=True, on_change=_cfg)
            tri = ft.TextField(label="کانال همزمان", value=st["turbo_rate"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE, expand=True, on_change=_cfg)
            di = ft.TextField(label="تاخیر (0=فوری)", value=st["turbo_delay"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, expand=True, on_change=_cfg)
            stat = ft.Text(st["turbo_status"], size=12, color="#10B981" if st["turbo_running"] else TEXT_MUTED)
            def set_ts(t: str, col: str = "#10B981"): st["turbo_status"] = t; stat.value, stat.color = t, col; up_ctrl(stat)

            async def run_t():
                total = max(1, int(st["turbo_count"] or 100)) if (st["turbo_count"] or "").isdigit() else 100
                rate = max(1, min(25, int(st["turbo_rate"] or 10))) if (st["turbo_rate"] or "").isdigit() else 10
                try: dly = max(0.0, float(st["turbo_delay"] or 0.0))
                except ValueError: dly = 0.0
                use_al, use_rh = bool(al_r["val"]), bool(rh_r["val"])
                rpool = [m["id"] for m in st["recent_messages"][:10] if m.get("id") is not None] if use_rh else None
                raw_t, txt = (tb.value or "").strip(), (mi.value or "").strip()
                rep = st["reply_to_id"] if st["reply_chat_id"] == raw_t else None
                box = {"idx": 0, "done": 0, "fail": 0}
                flood_box = [0]
                t0 = time.monotonic()

                try:
                    boost_sqlite_session(c, SESSION_PATH)
                    await ensure_online(c, False)
                    peer = await resolve_peer(c, raw_t)

                    async def _ui_ticker():
                        while st["turbo_running"]:
                            await asyncio.sleep(0.55)
                            if not st["turbo_running"]: break
                            if flood_box[0] > 0:
                                set_ts(f"⏳ مکث سرور ({flood_box[0]}ث) | ارسال شده: {box['done']}/{total}", "#F59E0B")
                            else:
                                rps = box["done"] / max(0.1, time.monotonic() - t0)
                                set_ts(f"⚡ روان و فعال: {box['done']}/{total} | سرعت: {rps:.1f}/ث", "#10B981")

                    async def _worker(wid: int):
                        if use_al and dly == 0: await asyncio.sleep(wid * 0.03)
                        while st["turbo_running"]:
                            i = box["idx"]
                            if i >= total: break
                            box["idx"] = i + 1
                            ok = await send_pipeline_msg(c, peer, raw_t, txt, rep, rpool, flood_box)
                            if ok: box["done"] += 1
                            else: box["fail"] += 1
                            if dly > 0 and box["idx"] < total and st["turbo_running"]:
                                await asyncio.sleep(dly)
                            else:
                                await asyncio.sleep(0.005)

                    tk = asyncio.create_task(_ui_ticker())
                    workers_cnt = min(rate, total) if use_al else min(4, total)
                    await asyncio.gather(*(_worker(w) for w in range(workers_cnt)))
                    was_running = st["turbo_running"]
                    st["turbo_running"] = False
                    tk.cancel()
                    set_ts(f"✅ پایان ارسال: {box['done']}/{total}" if was_running else f"⛔ متوقف شد: {box['done']}/{total}", "#10B981" if was_running else "#F59E0B")
                except Exception as ex:
                    set_ts(f"❌ خطا: {ex}", RED_NEON)
                finally:
                    st["turbo_running"] = False; tl.value, tbtn.bgcolor = "🚀 شروع توربو", RED_PRIMARY; up_ctrl(tbtn)

            async def _tog(e):
                if st["turbo_running"]: st["turbo_running"] = False; set_ts("⏳ در حال توقف فوری...", "#F59E0B"); return
                if not (tb.value or "").strip() or not (mi.value or "").strip(): return
                st.update({"turbo_count": ci.value or "100", "turbo_rate": tri.value or "10", "turbo_delay": di.value or "0", "turbo_running": True})
                tl.value, tbtn.bgcolor = "⛔ توقف توربو", RED_DARK; up_ctrl(tbtn); asyncio.create_task(run_t())

            tbtn, tl = make_btn("⛔ توقف توربو" if st["turbo_running"] else "🚀 شروع توربو", _tog, bgcolor=RED_DARK if st["turbo_running"] else RED_PRIMARY, height=44)
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("🚀 ارسال توربو فوق‌سریع", size=15, weight=ft.FontWeight.BOLD), rep_banner(), tb, mi, ft.Row(spacing=5, controls=[ci, tri, di]), al_c, rh_c, tbtn, stat]))

        # ==========================================
        # تب اختصاصی آلترا ۱: ریم کامل ممبرهای گپ
        # ==========================================
        def build_kick_all():
            gid_in = ft.TextField(label="شناسه یا آیدی گپ انتخاب‌شده", value=st["kick_target_id"], text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, on_change=lambda e: st.update({"kick_target_id": (e.control.value or "").strip(), "kick_has_perm": None, "kick_cached_cid": "", "kick_cached_members": []}))
            g_col = ft.Column(spacing=6, height=185, scroll=ft.ScrollMode.AUTO)
            sel_info = ft.Text(
                f"🎯 گپ انتخاب‌شده: {st['kick_target_title']} ({st['kick_target_id']})" if st["kick_target_id"] else "⚠️ هنوز گپی انتخاب نشده است",
                size=12, color="#10B981" if st["kick_target_id"] else "#F59E0B", weight=ft.FontWeight.W_600
            )
            k_stat = ft.Text(st["kick_status"], size=12, color=RED_NEON if st["kick_has_perm"] is False else ("#10B981" if st["kick_has_perm"] is True else TEXT_MUTED))

            def set_ks(t: str, col: str = TEXT_MUTED):
                st["kick_status"] = t; k_stat.value, k_stat.color = t, col; up_ctrl(k_stat)

            async def inspect_group(cid: str, title: str):
                st.update({"kick_target_id": cid, "kick_target_title": title, "kick_has_perm": None, "kick_members_count": 0, "kick_cached_cid": "", "kick_cached_members": []})
                gid_in.value = cid
                sel_info.value, sel_info.color = f"🎯 گپ انتخاب‌شده: {title} ({cid})", "#10B981"
                draw_groups()
                set_ks(f"⏳ در حال اسکن کامل ممبرهای «{title}»...", "#F59E0B")
                safe_up()
                try:
                    await ensure_online(c, False)
                    my_ids = await get_my_ids(c)
                    members, cands = await get_group_members(c, cid, my_ids, fetch_all=True)
                    st["kick_has_perm"] = True
                    st["kick_members_count"] = len(members)
                    st["kick_cached_cid"] = cid
                    st["kick_cached_members"] = members
                    st["kick_cached_peers"] = cands
                    if len(members) > 0:
                        set_ks(f"✅ آماده ریم یکجا (۰ ثانیه) | ممبرهای گپ «{title}»: {len(members)} نفر", "#10B981")
                    else:
                        set_ks(f"⚠️ ممبری در «{title}» یافت نشد.", "#F59E0B")
                except Exception as ex:
                    if is_perm_denied(str(ex)):
                        st["kick_has_perm"] = False
                        set_ks(f"❌ دسترسی ادمین برای ریم ممبر در «{title}» ندارید!", RED_NEON)
                    else:
                        set_ks(f"⚠️ خطای اسکن: {ex}", "#F59E0B")

            def draw_groups():
                g_col.controls.clear()
                groups = [x for x in st["dialogs"] if x["kind"] == "group"]
                if not groups:
                    msg = "⏳ در حال دریافت لیست گپ‌ها..." if st["dialogs_loading"] else "گپی یافت نشد. دکمه بروزرسانی لیست گپ‌ها را بزنید."
                    g_col.controls.append(ft.Text(msg, size=12, color=TEXT_MUTED))
                    return
                for it in groups:
                    cid, title = it["id"], it["title"]
                    sel = st["kick_target_id"] == cid
                    g_col.controls.append(ft.Container(
                        padding=ft.Padding.all(8), border_radius=ft.BorderRadius.all(9), ink=True,
                        bgcolor="#1C0A10" if sel else BG_INPUT,
                        border=ft.Border.all(1.5 if sel else 1, RED_NEON if sel else BORDER_CRIMSON),
                        on_click=bind_async(lambda e, i=cid, t=title: inspect_group(i, t)),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Column(spacing=1, expand=True, controls=[
                                ft.Text(f"👥 {title}", size=13, weight=ft.FontWeight.W_600, color=TEXT_WHITE),
                                ft.Text(f"شناسه: {cid}", size=11, color=TEXT_MUTED),
                            ]),
                            ft.Text("✅ انتخاب‌شده" if sel else "انتخاب گپ", size=12, color=RED_NEON if sel else "#64748B"),
                        ]),
                    ))

            async def _rel_groups(e):
                set_ks("⏳ در حال دریافت لیست گپ‌ها...", "#F59E0B")
                await fetch_dialogs(150)
                draw_groups()
                g_cnt = sum(1 for x in st["dialogs"] if x["kind"] == "group")
                set_ks(f"✅ {g_cnt} گپ بارگذاری شد. روی گپ مورد نظر بزنید.", "#10B981")

            async def run_kick_all():
                cid = (gid_in.value or st["kick_target_id"] or "").strip()
                title = st["kick_target_title"] or cid
                if not cid:
                    st["kick_running"] = False; kl.value, kbtn.bgcolor = "🗑️ ریم کامل کل ممبرهای گپ", RED_PRIMARY; up_ctrl(kbtn)
                    set_ks("❌ ابتدا یک گپ را انتخاب کنید!", RED_NEON); return

                box = {"kicked": 0, "skipped": 0, "fail": 0, "no_perm": False}
                locked_caller = {"fn": None}
                t_start = time.monotonic()

                try:
                    await ensure_online(c, False)
                    my_ids = await get_my_ids(c)
                    if not my_ids:
                        set_ks("❌ خطا در شناسایی اکانت شما؛ عملیات برای جلوگیری از لفت متوقف شد.", RED_NEON)
                        return

                    if st["kick_cached_cid"] == cid and st["kick_cached_members"]:
                        raw_list = list(st["kick_cached_members"])
                        peer_cands = list(st["kick_cached_peers"])
                    else:
                        set_ks(f"⏳ در حال دریافت لیست ممبرهای «{title}»...", "#F59E0B")
                        raw_list, peer_cands = await get_group_members(c, cid, my_ids, fetch_all=True)

                    members = [m for m in raw_list if not is_self_obj(m, my_ids)]
                    total = len(members)
                    if total == 0:
                        set_ks("⚠️ ممبری برای ریم یافت نشد.", "#F59E0B")
                        return

                    set_ks(f"⚡ شلیک یکجای ریم روی {total} ممبر...", "#F59E0B")
                    all_callers = prebuild_kick_callers(c, peer_cands)

                    async def kick_fast(user_obj):
                        if not st["kick_running"] or box["no_perm"]:
                            return
                        if is_self_obj(user_obj, my_ids):
                            box["skipped"] += 1
                            return
                        uid_str = extract_uid(user_obj)
                        if not uid_str or uid_str in my_ids or uid_str in ("0", "-1", "me", "self"):
                            box["skipped"] += 1
                            return
                        uid_val = int(uid_str) if uid_str.isdigit() else uid_str

                        if locked_caller["fn"] is not None:
                            try:
                                r = locked_caller["fn"](user_obj, uid_val)
                                if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=8.0)
                                box["kicked"] += 1
                                return
                            except Exception as ex:
                                es = str(ex)
                                low = es.lower()
                                if any(k in low for k in ("user_admin", "creator", "participant_id_invalid")):
                                    box["skipped"] += 1; return
                                if is_perm_denied(es):
                                    box["no_perm"] = True; st["kick_running"] = False; return
                                w = getattr(ex, "seconds", None) or (int(m.group(1)) if (m := re.search(r"(?:wait of|flood_wait[_ ]?)(\d+)", low)) else None)
                                if w:
                                    await asyncio.sleep(min(int(w) + 1, 15))
                                    try:
                                        r2 = locked_caller["fn"](user_obj, uid_val)
                                        if inspect.isawaitable(r2): await asyncio.wait_for(r2, timeout=8.0)
                                        box["kicked"] += 1; return
                                    except Exception: pass
                                box["fail"] += 1; return

                        for _, fn in all_callers:
                            try:
                                r = fn(user_obj, uid_val)
                                if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=8.0)
                                locked_caller["fn"] = fn
                                box["kicked"] += 1
                                return
                            except TypeError:
                                continue
                            except Exception as ex:
                                es = str(ex)
                                low = es.lower()
                                if any(k in low for k in ("user_admin", "creator", "participant_id_invalid")):
                                    box["skipped"] += 1; return
                                if is_perm_denied(es):
                                    box["no_perm"] = True; st["kick_running"] = False; return
                        box["fail"] += 1

                    idx_lock = 0
                    while idx_lock < total and locked_caller["fn"] is None and st["kick_running"] and not box["no_perm"]:
                        await kick_fast(members[idx_lock])
                        idx_lock += 1

                    if idx_lock < total and st["kick_running"] and not box["no_perm"]:
                        await asyncio.gather(*(kick_fast(m) for m in members[idx_lock:]), return_exceptions=True)

                    elapsed = max(0.01, time.monotonic() - t_start)
                    was_running = st["kick_running"]
                    st["kick_running"] = False
                    st["kick_cached_cid"] = ""
                    st["kick_cached_members"] = []

                    if box["no_perm"]:
                        st["kick_has_perm"] = False
                        set_ks(f"❌ دسترسی ادمین ندارید! ({box['kicked']} انجام شد).", RED_NEON)
                    elif was_running:
                        set_ks(f"⚡ ریم یکجا کامل شد! {box['kicked']} از {total} ممبر در {elapsed:.2f} ثانیه حذف شدند ✅", "#10B981")
                        log(f"🗑️ ریم کامل گپ «{title}» در {elapsed:.2f} ثانیه ({box['kicked']} ممبر) ✅", "#10B981")
                    else:
                        set_ks(f"⛔ متوقف شد ({box['kicked']} از {total} ممبر حذف شدند).", "#F59E0B")
                except Exception as ex:
                    if is_perm_denied(str(ex)):
                        st["kick_has_perm"] = False
                        set_ks(f"❌ دسترسی ادمین در «{title}» ندارید!", RED_NEON)
                    else:
                        set_ks(f"❌ خطا در ریم ممبرها: {ex}", RED_NEON)
                finally:
                    st["kick_running"] = False; kl.value, kbtn.bgcolor = "🗑️ ریم کامل کل ممبرهای گپ", RED_PRIMARY; up_ctrl(kbtn)

            async def _tog_kick(e):
                if st["kick_running"]:
                    st["kick_running"] = False
                    set_ks("⏳ در حال توقف فوری ریم...", "#F59E0B")
                    return
                cid = (gid_in.value or st["kick_target_id"] or "").strip()
                if not cid:
                    set_ks("❌ ابتدا یک گپ را از لیست زیر انتخاب کنید!", RED_NEON)
                    return
                st["kick_running"] = True
                kl.value, kbtn.bgcolor = "⛔ توقف ریم ممبرها", RED_DARK
                up_ctrl(kbtn)
                asyncio.create_task(run_kick_all())

            st["on_dlg_cb"] = lambda: (draw_groups(), safe_up())
            rg_btn, _ = make_btn("🔄 بروزرسانی لیست گپ‌ها", _rel_groups, height=38, expand=True)
            chk_btn, _ = make_btn("🔍 بررسی مجدد ممبرها", lambda e: inspect_group((gid_in.value or st["kick_target_id"] or "").strip(), st["kick_target_title"] or (gid_in.value or "").strip()), bgcolor=RED_DARK, height=38, expand=True)
            kbtn, kl = make_btn("⛔ توقف ریم ممبرها" if st["kick_running"] else "🗑️ ریم کامل کل ممبرهای گپ", _tog_kick, bgcolor=RED_DARK if st["kick_running"] else RED_PRIMARY, height=46)
            draw_groups()
            return ft.Container(
                bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, BORDER_ACTIVE),
                content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                    ft.Text("👑 ریم کامل ممبرهای گپ (ویژه آلترا)", size=15, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                    gid_in,
                    ft.Row(spacing=6, controls=[rg_btn, chk_btn]),
                    sel_info,
                    g_col,
                    kbtn,
                    k_stat,
                ]),
            )

        # ==========================================
        # تب اختصاصی آلترا ۲: اد ممبر فوق‌سریع بدون لگ + لینکدونی
        # ==========================================
        def build_add_members():
            ld_col = ft.Column(spacing=6, height=135, scroll=ft.ScrollMode.AUTO)
            ld_sel_lbl = ft.Text(
                f"📢 لینکدونی‌های انتخاب‌شده: {len(st['selected_linkdonis'])} مورد",
                size=12, color="#10B981" if st["selected_linkdonis"] else "#F59E0B", weight=ft.FontWeight.W_600,
            )
            ld_auto_card, ld_auto_ref = make_toggle(
                "🤖 عضویت موازی + میوت + بایگانی گپ‌های لینکدونی",
                "استخراج لینک‌ها، عضویت فوری، بی‌صدا کردن و انتقال به بایگانی",
                st["add_auto_linkdoni"],
                lambda v: (st.update({"add_auto_linkdoni": v}), safe_up()),
            )

            def draw_linkdonis():
                ld_col.controls.clear()
                flt = st["linkdoni_filter"]
                if flt == "channel":
                    lst = [x for x in st["dialogs"] if x["kind"] == "channel"]
                elif flt == "group":
                    lst = [x for x in st["dialogs"] if x["kind"] == "group"]
                else:
                    lst = [x for x in st["dialogs"] if x["kind"] in ("channel", "group")]

                if not lst:
                    msg = "⏳ در حال دریافت لیست کانال‌ها و گپ‌ها..." if st["dialogs_loading"] else "موردی یافت نشد. دکمه بروزرسانی را بزنید."
                    ld_col.controls.append(ft.Text(msg, size=12, color=TEXT_MUTED))
                    return

                for it in lst:
                    cid, title, kind = it["id"], it["title"], it["kind"]
                    sel = cid in st["selected_linkdonis"]
                    badge = "📢 کانال" if kind == "channel" else "👥 گپ"
                    ld_col.controls.append(ft.Container(
                        padding=ft.Padding.all(8), border_radius=ft.BorderRadius.all(9), ink=True,
                        bgcolor="#0C1F1A" if sel else BG_INPUT,
                        border=ft.Border.all(1.5 if sel else 1, "#10B981" if sel else BORDER_CRIMSON),
                        on_click=bind_async(_tog_linkdoni, cid, title),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Column(spacing=1, expand=True, controls=[
                                ft.Text(f"{badge} | {title}", size=13, weight=ft.FontWeight.W_600, color=TEXT_WHITE),
                                ft.Text(f"شناسه: {cid}", size=11, color=TEXT_MUTED),
                            ]),
                            ft.Text("✅ لینکدونی" if sel else "انتخاب", size=12, color="#10B981" if sel else "#64748B"),
                        ]),
                    ))

            async def _tog_linkdoni(e, cid: str, title: str):
                if cid in st["selected_linkdonis"]:
                    del st["selected_linkdonis"][cid]
                else:
                    st["selected_linkdonis"][cid] = title
                ld_sel_lbl.value = f"📢 لینکدونی‌های انتخاب‌شده: {len(st['selected_linkdonis'])} مورد"
                ld_sel_lbl.color = "#10B981" if st["selected_linkdonis"] else "#F59E0B"
                draw_linkdonis()
                safe_up()

            async def _set_ld_flt(e, m: str):
                st["linkdoni_filter"] = m
                ld_fa.bgcolor = RED_PRIMARY if m == "all" else BG_INPUT
                ld_fc.bgcolor = RED_PRIMARY if m == "channel" else BG_INPUT
                ld_fg.bgcolor = RED_PRIMARY if m == "group" else BG_INPUT
                draw_linkdonis(); safe_up()

            async def _clr_linkdonis(e):
                st["selected_linkdonis"].clear()
                ld_sel_lbl.value = "📢 لینکدونی‌های انتخاب‌شده: 0 مورد"
                ld_sel_lbl.color = "#F59E0B"
                draw_linkdonis(); safe_up()

            ld_fa, _ = make_btn("همه", bind_async(_set_ld_flt, "all"), bgcolor=RED_PRIMARY if st["linkdoni_filter"] == "all" else BG_INPUT, height=32, expand=True)
            ld_fc, _ = make_btn("📢 کانال‌ها", bind_async(_set_ld_flt, "channel"), bgcolor=RED_PRIMARY if st["linkdoni_filter"] == "channel" else BG_INPUT, height=32, expand=True)
            ld_fg, _ = make_btn("👥 گپ‌ها", bind_async(_set_ld_flt, "group"), bgcolor=RED_PRIMARY if st["linkdoni_filter"] == "group" else BG_INPUT, height=32, expand=True)
            ld_clr, _ = make_btn("پاک کردن", _clr_linkdonis, color=RED_NEON, kind="text")
            draw_linkdonis()

            tid_in = ft.TextField(label="شناسه یا آیدی گپ/کانال مقصد", value=st["add_target_id"], text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, on_change=lambda e: st.update({"add_target_id": (e.control.value or "").strip()}))
            d_col = ft.Column(spacing=6, height=135, scroll=ft.ScrollMode.AUTO)
            sel_lbl = ft.Text(
                f"🎯 مقصد اد ممبر: {st['add_target_title']} ({st['add_target_id']})" if st["add_target_id"] else "⚠️ هنوز گپ یا کانالی برای مقصد انتخاب نشده است",
                size=12, color="#10B981" if st["add_target_id"] else "#F59E0B", weight=ft.FontWeight.W_600,
            )

            accs_list_col = ft.Column(spacing=4)
            accs_count_lbl = ft.Text("", size=12, color="#F59E0B", weight=ft.FontWeight.BOLD)
            ex_phone_in = ft.TextField(label="شماره اکانت کمکی (اختیاری)", value=st["extra_login_phone"], hint_text="0912... یا +1...", keyboard_type=ft.KeyboardType.PHONE, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)
            ex_code_in = ft.TextField(label="کد تایید اکانت کمکی", hint_text="12345", visible=st["extra_login_otp_step"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
            ex_pw_in = ft.TextField(label="رمز دومرحله‌ای", password=True, can_reveal_password=True, visible=st["extra_login_2fa"], text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
            ex_stat = ft.Text("اکانت‌های کمکی را اضافه کنید تا ظرفیت اد روزانه چند برابر شود.", size=11, color=TEXT_MUTED)

            def refresh_accs_ui():
                total_a = 1 + len(st["extra_accounts"])
                accs_count_lbl.value = f"👥 اکانت‌های متصل: {total_a} اکانت (۱ اصلی + {len(st['extra_accounts'])} کمکی)"
                accs_list_col.controls.clear()
                accs_list_col.controls.append(
                    ft.Container(
                        padding=ft.Padding.symmetric(horizontal=8, vertical=5),
                        border_radius=ft.BorderRadius.all(8),
                        bgcolor="#0C1F1A",
                        border=ft.Border.all(1, "#10B981"),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text("👑 اکانت ۱: اکانت اصلی (متصل)", size=12, color="#10B981", weight=ft.FontWeight.W_600),
                            ft.Text("فعال", size=11, color="#10B981"),
                        ]),
                    )
                )
                for idx, ac in enumerate(st["extra_accounts"]):
                    del_b, _ = make_btn("حذف", bind_async(_del_extra_acc, idx), color=RED_NEON, kind="text")
                    label_txt = f"📱 اکانت {idx + 2}: {ac.get('name') or 'کاربر'} ({ac.get('phone')})"
                    accs_list_col.controls.append(
                        ft.Container(
                            padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                            border_radius=ft.BorderRadius.all(8),
                            bgcolor=BG_INPUT,
                            border=ft.Border.all(1, BORDER_CRIMSON),
                            content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                                ft.Text(label_txt, size=12, color=TEXT_WHITE, expand=True),
                                del_b,
                            ]),
                        )
                    )

            async def _del_extra_acc(e, idx: int):
                if 0 <= idx < len(st["extra_accounts"]):
                    removed = st["extra_accounts"].pop(idx)
                    save_json(EXTRA_ACCS_FILE, st["extra_accounts"])
                    sp = removed.get("session", "")
                    if sp:
                        pref = os.path.basename(sp)
                        for f in os.listdir(STORAGE_DIR):
                            if f.startswith(pref):
                                try: os.remove(os.path.join(STORAGE_DIR, f))
                                except Exception: pass
                    refresh_accs_ui()
                    ex_stat.value, ex_stat.color = "اکانت کمکی حذف شد.", "#F59E0B"
                    safe_up()

            async def _send_extra_otp(e):
                fmts = normalize_phone_formats(ex_phone_in.value or "")
                if not fmts:
                    ex_stat.value, ex_stat.color = "❌ شماره موبایل معتبر وارد کنید.", RED_NEON; safe_up(); return
                if any(ac.get("phone") in fmts for ac in st["extra_accounts"]):
                    ex_stat.value, ex_stat.color = "⚠️ این شماره قبلاً اضافه شده است.", "#F59E0B"; safe_up(); return

                ex_otp_btn.disabled = True
                ex_stat.value, ex_stat.color = "⏳ در حال ارسال کد تایید...", RED_LIGHT
                safe_up()
                try:
                    if st["extra_login_client"] is not None:
                        try: await st["extra_login_client"].disconnect()
                        except Exception: pass
                    digits_only = "".join(ch for ch in fmts[0] if ch.isdigit())
                    sess_p = os.path.join(STORAGE_DIR, f"v3x_ex_{digits_only}_{int(time.time())}")
                    ec = create_splus_client(sess_p)
                    await asyncio.wait_for(ec.connect(), timeout=10.0)
                    res, used, err = None, fmts[0], None
                    for fmt in fmts:
                        try:
                            res = await asyncio.wait_for(ec.send_code_request(fmt), timeout=10.0)
                            used, err = fmt, None
                            break
                        except Exception as ex:
                            err = ex
                    if err: raise err
                    st.update({
                        "extra_login_client": ec,
                        "extra_login_phone": used,
                        "extra_login_sess": sess_p,
                        "extra_login_hash": getattr(res, "phone_code_hash", None),
                        "extra_login_otp_step": True,
                        "extra_login_2fa": False,
                    })
                    ex_code_in.visible = True
                    ex_cf_btn.visible = True
                    ex_pw_in.visible = False
                    ex_stat.value, ex_stat.color = f"✅ کد تایید به {used} ارسال شد.", "#10B981"
                except Exception as ex:
                    ex_stat.value, ex_stat.color = f"❌ خطا در ارسال کد: {ex}", RED_NEON
                finally:
                    ex_otp_btn.disabled = False
                    safe_up()

            async def _confirm_extra_otp(e):
                ec = st["extra_login_client"]
                if ec is None:
                    ex_stat.value, ex_stat.color = "❌ ابتدا درخواست کد بدهید.", RED_NEON; safe_up(); return
                code = (ex_code_in.value or "").strip()
                pwd = (ex_pw_in.value or "").strip()
                if not st["extra_login_2fa"] and len(code) < 4:
                    ex_stat.value, ex_stat.color = "❌ کد تایید را کامل وارد کنید.", RED_NEON; safe_up(); return

                ex_cf_btn.disabled = True
                ex_stat.value, ex_stat.color = "⏳ در حال ثبت اکانت کمکی...", RED_LIGHT
                safe_up()
                try:
                    if st["extra_login_2fa"]:
                        await asyncio.wait_for(ec.sign_in(password=pwd), timeout=10.0)
                    else:
                        try:
                            await asyncio.wait_for(
                                ec.sign_in(phone=st["extra_login_phone"], code=code, phone_code_hash=st["extra_login_hash"])
                                if st["extra_login_hash"]
                                else ec.sign_in(st["extra_login_phone"], code),
                                timeout=10.0,
                            )
                        except TypeError:
                            await asyncio.wait_for(ec.sign_in(st["extra_login_phone"], code), timeout=10.0)

                    boost_sqlite_session(ec, st["extra_login_sess"])
                    me = await asyncio.wait_for(ec.get_me(), timeout=7.0)
                    acc_name = f"{getattr(me, 'first_name', '') or ''} {getattr(me, 'last_name', '') or ''}".strip() or "اکانت کمکی"
                    try: await ec.disconnect()
                    except Exception: pass

                    st["extra_accounts"].append({
                        "phone": st["extra_login_phone"],
                        "name": acc_name,
                        "session": st["extra_login_sess"],
                    })
                    save_json(EXTRA_ACCS_FILE, st["extra_accounts"])
                    st.update({
                        "extra_login_client": None,
                        "extra_login_phone": "",
                        "extra_login_sess": "",
                        "extra_login_hash": None,
                        "extra_login_otp_step": False,
                        "extra_login_2fa": False,
                    })
                    ex_phone_in.value = ""
                    ex_code_in.value = ""
                    ex_pw_in.value = ""
                    ex_code_in.visible = False
                    ex_pw_in.visible = False
                    ex_cf_btn.visible = False
                    refresh_accs_ui()
                    ex_stat.value, ex_stat.color = f"✅ اکانت «{acc_name}» اضافه شد!", "#10B981"
                except Exception as ex:
                    if "password" in str(ex).lower() or "2fa" in str(ex).lower():
                        st["extra_login_2fa"] = True
                        ex_pw_in.visible = True
                        ex_stat.value, ex_stat.color = "رمز دومرحله‌ای این اکانت را وارد کنید.", "#F59E0B"
                    else:
                        ex_stat.value, ex_stat.color = f"❌ خطا در تایید: {ex}", RED_NEON
                finally:
                    ex_cf_btn.disabled = False
                    safe_up()

            ex_otp_btn, _ = make_btn("📲 ارسال کد تایید", _send_extra_otp, bgcolor=RED_DARK, height=38, expand=True)
            ex_cf_btn, _ = make_btn("✅ تایید و افزودن اکانت", _confirm_extra_otp, bgcolor="#059669", height=38, expand=True)
            ex_cf_btn.visible = st["extra_login_otp_step"]
            refresh_accs_ui()

            def _acfg(e):
                st["add_count"] = cnt_in.value or "100"
                st["add_delay"] = dly_in.value or "0"

            cnt_in = ft.TextField(label="تعداد ممبر (مثلاً 100)", value=st["add_count"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE, expand=True, on_change=_acfg)
            dly_in = ft.TextField(label="تاخیر (0 = فوری)", value=st["add_delay"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, expand=True, on_change=_acfg)
            turbo_add_card, turbo_add_ref = make_toggle(
                "⚡ اد انفجاری فوق‌سریع و بدون لگ (۱ ثانیه‌ای)",
                "ارسال دسته‌ای و موازی با access_hash کامل (خاموش = حالت آرام ضدلیمیـت)",
                st["add_turbo_mode"],
                lambda v: (st.update({"add_turbo_mode": v}), safe_up()),
            )
            a_stat = ft.Text(st["add_status"], size=12, color="#10B981" if st["add_running"] else TEXT_MUTED)

            def set_as(t: str, col: str = TEXT_MUTED):
                st["add_status"] = t; a_stat.value, a_stat.color = t, col; up_ctrl(a_stat)

            async def _pick_dest(e, cid: str, title: str, kind: str):
                st.update({"add_target_id": cid, "add_target_title": title, "add_target_kind": kind})
                tid_in.value = cid
                sel_lbl.value, sel_lbl.color = f"🎯 مقصد اد ممبر: {title} ({cid})", "#10B981"
                draw_dests()
                safe_up()

            def draw_dests():
                d_col.controls.clear()
                flt = st["add_filter"]
                if flt == "group":
                    lst = [x for x in st["dialogs"] if x["kind"] == "group"]
                elif flt == "channel":
                    lst = [x for x in st["dialogs"] if x["kind"] == "channel"]
                else:
                    lst = [x for x in st["dialogs"] if x["kind"] in ("group", "channel")]

                if not lst:
                    msg = "⏳ در حال دریافت لیست گپ‌ها و کانال‌ها..." if st["dialogs_loading"] else "گپ یا کانالی یافت نشد. دکمه بروزرسانی را بزنید."
                    d_col.controls.append(ft.Text(msg, size=12, color=TEXT_MUTED))
                    return

                for it in lst:
                    cid, title, kind = it["id"], it["title"], it["kind"]
                    sel = st["add_target_id"] == cid
                    badge = "📢 کانال" if kind == "channel" else "👥 گپ"
                    d_col.controls.append(ft.Container(
                        padding=ft.Padding.all(8), border_radius=ft.BorderRadius.all(9), ink=True,
                        bgcolor="#1C0A10" if sel else BG_INPUT,
                        border=ft.Border.all(1.5 if sel else 1, RED_NEON if sel else BORDER_CRIMSON),
                        on_click=bind_async(_pick_dest, cid, title, kind),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Column(spacing=1, expand=True, controls=[
                                ft.Text(f"{badge} | {title}", size=13, weight=ft.FontWeight.W_600, color=TEXT_WHITE),
                                ft.Text(f"شناسه: {cid}", size=11, color=TEXT_MUTED),
                            ]),
                            ft.Text("✅ مقصد" if sel else "انتخاب", size=12, color=RED_NEON if sel else "#64748B"),
                        ]),
                    ))

            async def _set_aflt(e, m: str):
                st["add_filter"] = m
                fa.bgcolor = RED_PRIMARY if m == "all" else BG_INPUT
                fg.bgcolor = RED_PRIMARY if m == "group" else BG_INPUT
                fc.bgcolor = RED_PRIMARY if m == "channel" else BG_INPUT
                draw_dests(); safe_up()

            async def _rel_all_lists(e):
                set_as("⏳ در حال بروزرسانی لیست لینکدونی‌ها و چت‌ها...", "#F59E0B")
                await fetch_dialogs(150)
                draw_linkdonis()
                draw_dests()
                gc_cnt = sum(1 for x in st["dialogs"] if x["kind"] in ("channel", "group"))
                set_as(f"✅ {gc_cnt} کانال و گپ بارگذاری شد.", "#10B981")

            async def _clear_add_cache(e):
                cid = (tid_in.value or st["add_target_id"] or "").strip()
                if cid:
                    hm = load_json(ADD_HISTORY_FILE, {})
                    hm.pop(cid, None)
                    save_json(ADD_HISTORY_FILE, hm)
                save_json(JOINED_LINKS_FILE, [])
                set_as("🧹 حافظه لینک‌های عضو‌شده و کاربران قبلی پاک شد.", "#10B981")

            async def run_add_members():
                cid = (tid_in.value or st["add_target_id"] or "").strip()
                title = st["add_target_title"] or cid
                if not cid:
                    st["add_running"] = False; al_lbl.value, abtn.bgcolor = "➕ شروع اد ممبر (فوق‌سریع)", RED_PRIMARY; up_ctrl(abtn)
                    set_as("❌ ابتدا گپ یا کانال مقصد را انتخاب کنید!", RED_NEON); return

                target_n = max(1, int(st["add_count"] or 100)) if (st["add_count"] or "").isdigit() else 100
                try: base_dly = max(0.0, float(st["add_delay"] or 0.0))
                except ValueError: base_dly = 0.0
                use_turbo = bool(turbo_add_ref["val"])
                use_ld = bool(ld_auto_ref["val"])
                linkdoni_ids = set(st["selected_linkdonis"].keys())

                status_box = {"text": "⏳ شروع عملیات...", "color": "#F59E0B"}
                stats_box = {"added": 0, "skipped": 0, "pool_rem": 0}
                active_accs = []
                priority_cids = []
                t_start = time.monotonic()

                hist_map = load_json(ADD_HISTORY_FILE, {})
                tried_set = set(str(x) for x in hist_map.get(cid, []))
                joined_links_cache = set(str(x).lower() for x in load_json(JOINED_LINKS_FILE, []))

                def flush_history():
                    try:
                        hist_map[cid] = list(tried_set)[-12000:]
                        save_json(ADD_HISTORY_FILE, hist_map)
                        save_json(JOINED_LINKS_FILE, list(joined_links_cache)[-5000:])
                    except Exception:
                        pass

                def classify_err(es: str) -> str:
                    low = es.lower()
                    if is_group_cap_error(es):
                        return "GROUP_CAP"
                    if any(k in low for k in ("peer_flood", "spam", "too_many", "limit_exceeded", "محدود")):
                        return "PEER_FLOOD"
                    m = re.search(r"(?:wait of|flood_wait[_ ]?)(\d+)", low)
                    if m:
                        return f"FLOOD:{m.group(1)}"
                    if is_perm_denied(es):
                        return "NO_PERM"
                    if any(k in low for k in ("privacy", "already", "not_mutual", "channels_too_much", "bot", "kicked", "banned", "حریم")):
                        return "SKIP"
                    if "invalid" in low:
                        return "INVALID"
                    return "ERR"

                async def _ui_ticker():
                    last_txt = ""
                    while st["add_running"]:
                        await asyncio.sleep(0.45)
                        if not st["add_running"]: break
                        cur_txt = status_box["text"]
                        if cur_txt != last_txt:
                            last_txt = cur_txt
                            set_as(cur_txt, status_box["color"])

                tk = asyncio.create_task(_ui_ticker())

                try:
                    boost_sqlite_session(c, SESSION_PATH)
                    await ensure_online(c, False)
                    main_ids = await get_my_ids(c)
                    all_my_ids = set(main_ids)

                    # ====================================================
                    # مرحله ۱: اسکن سریع لینکدونی‌ها + عضویت موازی + میوت + بایگانی
                    # ====================================================
                    if use_ld and linkdoni_ids:
                        extracted_links = []
                        seen_l = set()
                        ld_list = list(linkdoni_ids)
                        status_box["text"] = f"📢 استخراج لینک گپ از {len(ld_list)} لینکدونی..."

                        async def _scan_one_ld(ld_cid: str):
                            for p_cand in (await get_peer_candidates(c, ld_cid))[:1]:
                                try:
                                    ld_msgs = await get_msgs_list(c, p_cand, 120)
                                    for m in ld_msgs:
                                        txt = (getattr(m, "raw_text", None) or getattr(m, "text", None) or getattr(m, "message", None) or getattr(m, "caption", None) or "").strip()
                                        for lk in extract_invite_links(txt):
                                            nlk = lk.lower()
                                            if nlk not in seen_l and nlk not in joined_links_cache:
                                                seen_l.add(nlk)
                                                extracted_links.append(lk)
                                except Exception:
                                    pass

                        await asyncio.gather(*(_scan_one_ld(x) for x in ld_list))

                        if extracted_links and st["add_running"]:
                            joined_ok = 0
                            sem = asyncio.Semaphore(5)

                            async def _join_worker(lk: str):
                                nonlocal joined_ok
                                if not st["add_running"]: return
                                async with sem:
                                    if not st["add_running"]: return
                                    j_stat, chat_obj = await join_group_by_link(c, lk)
                                    if j_stat in ("JOINED", "ALREADY"):
                                        joined_links_cache.add(lk.lower())
                                        if j_stat == "JOINED":
                                            joined_ok += 1
                                        status_box["text"] = f"🔗 عضویت + میوت + بایگانی: {joined_ok}/{len(extracted_links)} گپ..."
                                        if chat_obj is not None:
                                            asyncio.create_task(mute_and_archive_chat(c, chat_obj))
                                            ncid = getattr(chat_obj, "id", None) or getattr(chat_obj, "guid", None)
                                            if ncid is not None:
                                                priority_cids.append(str(ncid))
                                                if str(ncid).lstrip("-").isdigit():
                                                    priority_cids.append(f"-100{abs(int(ncid))}")
                                    elif j_stat == "INVALID":
                                        joined_links_cache.add(lk.lower())

                            await asyncio.gather(*(_join_worker(lk) for lk in extracted_links))
                            if st["add_running"]:
                                await fetch_dialogs(150)

                    if not st["add_running"]:
                        return

                    # ====================================================
                    # مرحله ۲: آماده‌سازی اکانت اصلی و اکانت‌های کمکی
                    # ====================================================
                    main_peers = await get_peer_candidates(c, cid)
                    active_accs.append({
                        "idx": 1,
                        "label": "اکانت اصلی",
                        "is_main": True,
                        "client": c,
                        "ids": set(main_ids),
                        "peers": main_peers,
                        "batch_callers": prebuild_batch_add_callers(c, main_peers),
                        "callers": prebuild_add_callers(c, main_peers),
                        "locked_batch": None,
                        "batch_ok": True,
                        "locked_fn": None,
                        "streak": 0,
                        "cooldown_until": 0.0,
                        "capped": False,
                        "added": 0,
                        "peer_floods": 0,
                    })

                    if st["extra_accounts"]:
                        status_box["text"] = f"🔌 اتصال همزمان به {len(st['extra_accounts'])} اکانت کمکی..."
                        for e_i, ac_info in enumerate(st["extra_accounts"]):
                            sp = ac_info.get("session", "")
                            if not sp: continue
                            try:
                                ec = create_splus_client(sp)
                                await asyncio.wait_for(ec.connect(), timeout=8.0)
                                if await ec.is_user_authorized():
                                    eme = await asyncio.wait_for(ec.get_me(), timeout=6.0)
                                    e_ids = extract_all_uids(eme)
                                    all_my_ids.update(e_ids)
                                    e_peers = await get_peer_candidates(ec, cid)
                                    active_accs.append({
                                        "idx": e_i + 2,
                                        "label": ac_info.get("name") or ac_info.get("phone") or f"کمکی {e_i + 1}",
                                        "is_main": False,
                                        "client": ec,
                                        "ids": e_ids,
                                        "peers": e_peers,
                                        "batch_callers": prebuild_batch_add_callers(ec, e_peers),
                                        "callers": prebuild_add_callers(ec, e_peers),
                                        "locked_batch": None,
                                        "batch_ok": True,
                                        "locked_fn": None,
                                        "streak": 0,
                                        "cooldown_until": 0.0,
                                        "capped": False,
                                        "added": 0,
                                        "peer_floods": 0,
                                    })
                                    for e_uid in e_ids:
                                        uid_v = int(e_uid) if e_uid.isdigit() else e_uid
                                        for _, m_fn in active_accs[0]["callers"][:3]:
                                            try:
                                                r_inv = m_fn(eme, uid_v)
                                                if inspect.isawaitable(r_inv): await asyncio.wait_for(r_inv, timeout=5.0)
                                                break
                                            except Exception:
                                                continue
                                else:
                                    try: await ec.disconnect()
                                    except Exception: pass
                            except Exception:
                                pass

                    # ====================================================
                    # مرحله ۳: استخراج سریع کاربران دارای access_hash کامل
                    # ====================================================
                    candidates = await harvest_fast_pool(
                        c, cid, all_my_ids, target_n,
                        priority_cids=priority_cids,
                        linkdoni_cids=linkdoni_ids,
                        status_box=status_box,
                    )
                    if not candidates:
                        st["add_running"] = False
                        tk.cancel()
                        set_as("⚠️ کاربر جدیدی در گپ‌ها برای اد یافت نشد (حافظه را ریست کنید یا لینکدونی جدید انتخاب کنید).", "#F59E0B")
                        return

                    # ====================================================
                    # مرحله ۴: اجرای اد ممبر فوق‌سریع بدون لگ
                    # ====================================================
                    async def try_batch_add(acc_slot: dict, u_objs: list) -> tuple[str, int]:
                        u_ids = []
                        for uo in u_objs:
                            us = extract_uid(uo)
                            u_ids.append(int(us) if us.isdigit() else us)

                        if acc_slot["locked_batch"] is not None:
                            try:
                                res = acc_slot["locked_batch"](u_objs, u_ids)
                                if inspect.isawaitable(res): res = await asyncio.wait_for(res, timeout=9.0)
                                r_users = [u for u in getattr(res, "users", []) if not is_self_obj(u, all_my_ids)]
                                return "OK", (len(r_users) if r_users else len(u_objs))
                            except Exception as ex:
                                return classify_err(str(ex)), 0

                        for _, fn in acc_slot["batch_callers"]:
                            try:
                                res = fn(u_objs, u_ids)
                                if inspect.isawaitable(res): res = await asyncio.wait_for(res, timeout=9.0)
                                acc_slot["locked_batch"] = fn
                                r_users = [u for u in getattr(res, "users", []) if not is_self_obj(u, all_my_ids)]
                                return "OK", (len(r_users) if r_users else len(u_objs))
                            except TypeError:
                                continue
                            except Exception as ex:
                                tag = classify_err(str(ex))
                                if tag in ("PEER_FLOOD", "NO_PERM", "GROUP_CAP") or tag.startswith("FLOOD:"):
                                    acc_slot["locked_batch"] = fn
                                    return tag, 0
                                if tag in ("SKIP", "INVALID"):
                                    acc_slot["locked_batch"] = fn
                                    return "FALLBACK", 0
                        acc_slot["batch_ok"] = False
                        return "FALLBACK", 0

                    async def try_single_add(acc_slot: dict, u_obj) -> str:
                        uid_str = extract_uid(u_obj)
                        if not uid_str or uid_str in all_my_ids:
                            return "SKIP"
                        uid_val = int(uid_str) if uid_str.isdigit() else uid_str

                        if acc_slot["locked_fn"] is not None:
                            try:
                                r = acc_slot["locked_fn"](u_obj, uid_val)
                                if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=7.0)
                                return "OK"
                            except Exception as ex:
                                tag = classify_err(str(ex))
                                if tag != "ERR":
                                    return tag

                        for _, fn in acc_slot["callers"]:
                            try:
                                r = fn(u_obj, uid_val)
                                if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=7.0)
                                acc_slot["locked_fn"] = fn
                                return "OK"
                            except TypeError:
                                continue
                            except Exception as ex:
                                tag = classify_err(str(ex))
                                if tag in ("SKIP", "PEER_FLOOD", "NO_PERM", "GROUP_CAP") or tag.startswith("FLOOD:"):
                                    acc_slot["locked_fn"] = fn
                                    return tag
                        return "ERR"

                    rr_cursor = 0
                    cand_idx = 0
                    total_cands = len(candidates)
                    status_box["color"] = "#10B981"

                    while st["add_running"] and stats_box["added"] < target_n and cand_idx < total_cands:
                        avail = [a for a in active_accs if not a["capped"]]
                        if not avail:
                            st["add_running"] = False
                            tk.cancel()
                            set_as(f"🛑 سهمیه اد روزانه همه اکانت‌ها پر شد! اد موفق: {stats_box['added']} نفر ✅", "#F59E0B")
                            break

                        now_m = time.monotonic()
                        ready = [a for a in avail if a["cooldown_until"] <= now_m]
                        if not ready:
                            wait_s = max(1, int(min(a["cooldown_until"] - now_m for a in avail)) + 1)
                            status_box["color"] = "#F59E0B"
                            status_box["text"] = f"⏳ مکث سرور ({wait_s}ث) | اد موفق: {stats_box['added']}/{target_n}"
                            await asyncio.sleep(1.0)
                            continue

                        cur_acc = ready[rr_cursor % len(ready)]
                        if cur_acc["streak"] >= 8 and len(ready) > 1:
                            cur_acc["streak"] = 0
                            rr_cursor += 1
                            cur_acc = ready[rr_cursor % len(ready)]

                        rem_need = target_n - stats_box["added"]
                        # در حالت اد انفجاری، دسته‌های ۱۰تایی ارسال می‌شود
                        if use_turbo and cur_acc["batch_ok"] and rem_need > 1 and (total_cands - cand_idx) > 1:
                            c_len = min(10, rem_need, total_cands - cand_idx)
                            chunk = candidates[cand_idx : cand_idx + c_len]
                            b_res, b_cnt = await try_batch_add(cur_acc, chunk)
                            if b_res == "OK":
                                for uo in chunk:
                                    us = extract_uid(uo)
                                    if us: tried_set.add(us)
                                cand_idx += c_len
                                stats_box["added"] += b_cnt
                                cur_acc["added"] += b_cnt
                                cur_acc["streak"] += b_cnt
                                status_box["color"] = "#10B981"
                                status_box["text"] = f"⚡ اد انفجاری: {stats_box['added']}/{target_n} موفق | ردشده: {stats_box['skipped']}"
                                if base_dly > 0:
                                    await asyncio.sleep(base_dly)
                                continue
                            elif b_res == "GROUP_CAP":
                                st["add_running"] = False
                                tk.cancel()
                                set_as(f"🛑 سقف اد مستقیم گپ «{title}» در سرور پر شد ({stats_box['added']} نفر اد شدند).", "#F59E0B")
                                break
                            elif b_res == "PEER_FLOOD":
                                cur_acc["capped"] = True
                                rr_cursor += 1
                                continue
                            elif b_res.startswith("FLOOD:"):
                                w_sec = min(int(b_res.split(":")[1]) + 1, 45)
                                cur_acc["cooldown_until"] = time.monotonic() + w_sec
                                rr_cursor += 1
                                continue

                        # اد تک‌نفره (یا موازی در حالت توربو اگر اد دسته‌ای پشتیبانی نشد)
                        par_n = min(6, rem_need, total_cands - cand_idx) if use_turbo else 1
                        sub_chunk = candidates[cand_idx : cand_idx + par_n]
                        cand_idx += par_n

                        results = await asyncio.gather(*(try_single_add(cur_acc, uo) for uo in sub_chunk))
                        stop_all = False
                        for uo, s_res in zip(sub_chunk, results):
                            us = extract_uid(uo)
                            if s_res == "OK":
                                if us: tried_set.add(us)
                                stats_box["added"] += 1
                                cur_acc["added"] += 1
                                cur_acc["streak"] += 1
                                cur_acc["peer_floods"] = 0
                            elif s_res == "GROUP_CAP":
                                st["add_running"] = False
                                tk.cancel()
                                set_as(f"🛑 سقف اد مستقیم گپ «{title}» در سرور پر شد ({stats_box['added']} نفر اد شدند).", "#F59E0B")
                                stop_all = True
                                break
                            elif s_res == "NO_PERM":
                                cur_acc["capped"] = True
                                if cur_acc["is_main"] and len(avail) == 1:
                                    st["add_running"] = False
                                    tk.cancel()
                                    set_as(f"❌ دسترسی افزودن ممبر در «{title}» ندارید!", RED_NEON)
                                    stop_all = True
                                    break
                            elif s_res.startswith("FLOOD:"):
                                w_sec = min(int(s_res.split(":")[1]) + 1, 45)
                                cur_acc["cooldown_until"] = time.monotonic() + w_sec
                                rr_cursor += 1
                            elif s_res == "PEER_FLOOD":
                                cur_acc["peer_floods"] += 1
                                if cur_acc["peer_floods"] >= 2 or len(avail) > 1:
                                    cur_acc["capped"] = True
                                    rr_cursor += 1
                                else:
                                    cur_acc["cooldown_until"] = time.monotonic() + 20.0
                                    rr_cursor += 1
                            else:
                                if us and s_res == "SKIP":
                                    tried_set.add(us)
                                stats_box["skipped"] += 1

                        if stop_all:
                            break

                        status_box["color"] = "#10B981"
                        status_box["text"] = f"👑 اد موفق: {stats_box['added']}/{target_n} | ردشده: {stats_box['skipped']} | باقیمانده: {total_cands - cand_idx}"

                        if stats_box["added"] >= target_n:
                            break

                        if use_turbo:
                            if base_dly > 0:
                                await asyncio.sleep(base_dly)
                        else:
                            await asyncio.sleep(max(0.5, base_dly) + random.uniform(0.3, 0.9))

                    elapsed = max(0.05, time.monotonic() - t_start)
                    was_running = st["add_running"]
                    st["add_running"] = False
                    tk.cancel()
                    flush_history()

                    if was_running:
                        set_as(f"⚡ پایان عملیات در {elapsed:.1f}ث! {stats_box['added']} ممبر واقعی اد شدند (ردشده: {stats_box['skipped']}) ✅", "#10B981")
                        log(f"➕ اد ممبر به «{title}» در {elapsed:.1f}ث انجام شد ({stats_box['added']} نفر) ✅", "#10B981")
                    elif stats_box["added"] > 0 and "سقف" not in a_stat.value and "سهمیه" not in a_stat.value:
                        set_as(f"⛔ متوقف شد ({stats_box['added']} ممبر اد شدند).", "#F59E0B")
                except Exception as ex:
                    st["add_running"] = False
                    tk.cancel()
                    flush_history()
                    set_as(f"❌ خطا در اد ممبر: {ex}", RED_NEON)
                finally:
                    for ac_slot in active_accs:
                        if not ac_slot["is_main"]:
                            try: await ac_slot["client"].disconnect()
                            except Exception: pass
                    st["add_running"] = False; al_lbl.value, abtn.bgcolor = "➕ شروع اد ممبر (فوق‌سریع)", RED_PRIMARY; up_ctrl(abtn)

            async def _tog_add(e):
                if st["add_running"]:
                    st["add_running"] = False
                    set_as("⏳ در حال توقف فوری...", "#F59E0B")
                    return
                cid = (tid_in.value or st["add_target_id"] or "").strip()
                if not cid:
                    set_as("❌ ابتدا گپ یا کانال مقصد را انتخاب کنید!", RED_NEON)
                    return
                st["add_count"] = cnt_in.value or "100"
                st["add_delay"] = dly_in.value or "0"
                st["add_running"] = True
                al_lbl.value, abtn.bgcolor = "⛔ توقف عملیات", RED_DARK
                up_ctrl(abtn)
                asyncio.create_task(run_add_members())

            st["on_dlg_cb"] = lambda: (draw_linkdonis(), draw_dests(), safe_up())
            fa, _ = make_btn("همه", bind_async(_set_aflt, "all"), bgcolor=RED_PRIMARY if st["add_filter"] == "all" else BG_INPUT, height=32, expand=True)
            fg, _ = make_btn("👥 گپ‌ها", bind_async(_set_aflt, "group"), bgcolor=RED_PRIMARY if st["add_filter"] == "group" else BG_INPUT, height=32, expand=True)
            fc, _ = make_btn("📢 کانال‌ها", bind_async(_set_aflt, "channel"), bgcolor=RED_PRIMARY if st["add_filter"] == "channel" else BG_INPUT, height=32, expand=True)
            rd_btn, _ = make_btn("🔄 بروزرسانی لیست‌ها", _rel_all_lists, height=38, expand=True)
            clr_btn, _ = make_btn("🧹 ریست حافظه قبلی", _clear_add_cache, bgcolor=RED_DARK, height=38, expand=True)
            abtn, al_lbl = make_btn("⛔ توقف عملیات" if st["add_running"] else "➕ شروع اد ممبر (فوق‌سریع)", _tog_add, bgcolor=RED_DARK if st["add_running"] else RED_PRIMARY, height=46)
            draw_dests()
            return ft.Column(spacing=8, controls=[
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, "#10B981"),
                    content=ft.Column(spacing=7, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text("📢 ۱. انتخاب لینکدونی‌ها (منبع لینک گپ)", size=14, weight=ft.FontWeight.BOLD, color="#10B981"),
                            ld_clr,
                        ]),
                        ft.Row(spacing=5, controls=[ld_fa, ld_fc, ld_fg]),
                        ld_sel_lbl,
                        ld_col,
                        ld_auto_card,
                    ]),
                ),
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Text("👑 ۲. انتخاب مقصد و شروع اد ممبر", size=15, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                        tid_in,
                        ft.Row(spacing=6, controls=[rd_btn, clr_btn]),
                        ft.Row(spacing=5, controls=[fa, fg, fc]),
                        sel_lbl,
                        d_col,
                        ft.Row(spacing=6, controls=[cnt_in, dly_in]),
                        turbo_add_card,
                        abtn,
                        a_stat,
                    ]),
                ),
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON),
                    content=ft.Column(spacing=7, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Text("👥 ۳. اکانت‌های کمکی (افزایش سقف روزانه)", size=14, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                        accs_count_lbl,
                        accs_list_col,
                        ex_phone_in,
                        ex_code_in,
                        ex_pw_in,
                        ft.Row(spacing=6, controls=[ex_otp_btn, ex_cf_btn]),
                        ex_stat,
                    ]),
                ),
            ])

        # ==========================================
        # تب ساعت افق تهران کنار اسم
        # ==========================================
        def build_clock():
            lsl = ft.Text(f"🕒 آخرین همگام‌سازی: {st['last_clock_sync_str']}", size=12, color="#10B981")
            cc, cr = make_toggle("⏰ ساعت افق تهران کنار اسم", "لمس کنید تا روشن یا خاموش شود", bool(clock_cfg.get("enabled", False)), lambda v: (clock_cfg.update({"enabled": v}), save_json(CLOCK_CFG_FILE, clock_cfg), safe_up()))
            bc, br = make_toggle("🔒 سرویس ضدخواب اندروید", "فعال نگه داشتن ساعت در پس‌زمینه و قفل صفحه", bool(clock_cfg.get("bg_keep_alive", True)), lambda v: (clock_cfg.update({"bg_keep_alive": v}), save_json(CLOCK_CFG_FILE, clock_cfg), notify_android("start" if v else "stop"), safe_up()))
            bfi = ft.TextField(label="نام اصلی (بدون ساعت)", value=clock_cfg.get("base_first", ""), bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)
            bli = ft.TextField(label="نام خانوادگی (اختیاری)", value=clock_cfg.get("base_last", ""), bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)
            spi = ft.TextField(label="جداکننده", value=clock_cfg.get("sep", "|"), bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)
            sty = {"v": clock_cfg.get("style", "bold"), "p": clock_cfg.get("target_field", "first")}

            async def _fetch_nm(e):
                try:
                    async with clk_lock: await ensure_online(c); me = await asyncio.wait_for(c.get_me(), timeout=7.0)
                    bf, bl = strip_clock(getattr(me, "first_name", "") or ""), strip_clock(getattr(me, "last_name", "") or "")
                    bfi.value, bli.value = bf, bl; clock_cfg.update({"base_first": bf, "base_last": bl}); save_json(CLOCK_CFG_FILE, clock_cfg); log(f"نام دریافت شد: {bf} {bl}".strip(), "#10B981"); safe_up()
                except Exception as ex: log(f"خطا: {ex}", RED_NEON)

            async def _ap(e):
                bf, bl = strip_clock(bfi.value or ""), strip_clock(bli.value or "")
                if not bf and not bl:
                    try:
                        async with clk_lock: me = await asyncio.wait_for(c.get_me(), timeout=7.0)
                        bf, bl = strip_clock(getattr(me, "first_name", "") or ""), strip_clock(getattr(me, "last_name", "") or ""); bfi.value, bli.value = bf, bl
                    except Exception: pass
                clock_cfg.update({"enabled": cr["val"], "bg_keep_alive": br["val"], "base_first": bf, "base_last": bl, "style": sty["v"], "target_field": sty["p"], "sep": (spi.value or "|").strip()})
                save_json(CLOCK_CFG_FILE, clock_cfg); notify_android("start" if br["val"] else "stop"); st["last_clock_min"] = ""
                if cr["val"]: await sync_clock(c, True); lsl.value = f"🕒 آخرین همگام‌سازی: {st['last_clock_sync_str']}"
                else:
                    async with clk_lock: await apply_profile_name(c, bf or "User", bl)
                    log("ساعت غیرفعال شد ✅", RED_LIGHT)
                safe_up()

            async def _sty(e, v: str):
                sty["v"] = v; sn.bgcolor, sb.bgcolor, sm.bgcolor = (RED_PRIMARY if v == "normal" else BG_INPUT), (RED_PRIMARY if v == "bold" else BG_INPUT), (RED_PRIMARY if v == "mono" else BG_INPUT); safe_up()
            async def _pos(e, p: str):
                sty["p"] = p; pf.bgcolor, pl.bgcolor = (RED_PRIMARY if p == "first" else BG_INPUT), (RED_PRIMARY if p == "last" else BG_INPUT); safe_up()
            async def _bat(e): notify_android("battery")

            sn, _ = make_btn("14:30", bind_async(_sty, "normal"), bgcolor=RED_PRIMARY if sty["v"] == "normal" else BG_INPUT, height=34, expand=True)
            sb, _ = make_btn("𝟏𝟒:𝟑𝟎", bind_async(_sty, "bold"), bgcolor=RED_PRIMARY if sty["v"] == "bold" else BG_INPUT, height=34, expand=True)
            sm, _ = make_btn("𝟷𝟺:𝟹𝟶", bind_async(_sty, "mono"), bgcolor=RED_PRIMARY if sty["v"] == "mono" else BG_INPUT, height=34, expand=True)
            pf, _ = make_btn("کنار اسم", bind_async(_pos, "first"), bgcolor=RED_PRIMARY if sty["p"] == "first" else BG_INPUT, height=34, expand=True)
            pl, _ = make_btn("کنار فامیل", bind_async(_pos, "last"), bgcolor=RED_PRIMARY if sty["p"] == "last" else BG_INPUT, height=34, expand=True)
            gn, _ = make_btn("📥 خواندن اسم فعلی من", _fetch_nm, bgcolor=RED_DARK, height=36); ap, _ = make_btn("💾 ذخیره و اعمال ساعت", _ap, height=44); bt, _ = make_btn("🔋 حذف محدودیت باتری گوشی", _bat, bgcolor=BG_INPUT, color="#F59E0B", height=36)
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("⏰ ساعت افق تهران کنار اسم", size=15, weight=ft.FontWeight.BOLD), lsl, cc, bc, bt, gn, bfi, bli, spi, ft.Row(spacing=5, controls=[sn, sb, sm]), ft.Row(spacing=5, controls=[pf, pl]), ap]))

        def render_tab():
            body_host.controls.clear()
            tabs_map = {"chats": build_chats, "multi": build_multi, "turbo": build_turbo, "clock": build_clock}
            if is_ultra:
                tabs_map["kick"] = build_kick_all
                tabs_map["add_mem"] = build_add_members
            cur = st["active_tab"] if st["active_tab"] in tabs_map else "chats"
            body_host.controls.append(tabs_map[cur]())

        async def _sw(e, nm: str):
            if nm in ("kick", "add_mem") and not is_ultra:
                return
            if st["active_tab"] != nm:
                st["active_tab"] = nm
                for k, b in nav.items(): b.bgcolor = RED_PRIMARY if k == nm else BG_INPUT
                render_tab(); safe_up()

        async def _out(e):
            st.update({"turbo_running": False, "multi_running": False, "kick_running": False, "add_running": False, "my_ids": set()}); notify_android("stop")
            try: await c.log_out()
            except Exception: pass
            st["client"] = None
            for f in os.listdir(STORAGE_DIR):
                if f.startswith(os.path.basename(SESSION_PATH)):
                    try: os.remove(os.path.join(STORAGE_DIR, f))
                    except Exception: pass
            show_phone("از حساب خارج شدید.")

        ob, _ = make_btn("خروج", _out, color=RED_NEON, kind="text")
        b1, _ = make_btn("💬 چت‌ها", bind_async(_sw, "chats"), bgcolor=RED_PRIMARY, height=38, expand=True)
        b2, _ = make_btn("📨 چندتایی", bind_async(_sw, "multi"), bgcolor=BG_INPUT, height=38, expand=True)
        b3, _ = make_btn("🚀 توربو", bind_async(_sw, "turbo"), bgcolor=BG_INPUT, height=38, expand=True)
        b4, _ = make_btn("⏰ ساعت", bind_async(_sw, "clock"), bgcolor=BG_INPUT, height=38, expand=True)
        nav = {"chats": b1, "multi": b2, "turbo": b3, "clock": b4}

        top_controls = [
            ft.Container(bgcolor=BG_CARD, padding=10, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, "#F59E0B" if is_ultra else BORDER_ACTIVE), content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Row(spacing=8, controls=[ft.Text(plan_title, size=17, weight=ft.FontWeight.BOLD, color="#F59E0B" if is_ultra else RED_NEON), conn_badge]), ob])),
            ft.Row(spacing=5, controls=[b1, b2]),
            ft.Row(spacing=5, controls=[b3, b4]),
        ]
        if is_ultra:
            b5, _ = make_btn("🗑️ ریم کامل گپ", bind_async(_sw, "kick"), bgcolor=BG_INPUT, height=38, expand=True)
            b6, _ = make_btn("➕ اد ممبر", bind_async(_sw, "add_mem"), bgcolor=BG_INPUT, height=38, expand=True)
            nav["kick"] = b5
            nav["add_mem"] = b6
            top_controls.append(ft.Row(spacing=5, controls=[b5, b6]))

        render_tab()
        top_controls.extend([
            body_host,
            ft.Container(bgcolor=BG_CARD, padding=10, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=4, controls=[ft.Text("📜 گزارش عملکرد", size=12, color=RED_LIGHT), logs])),
            footer_box(),
        ])
        page.add(*top_controls)
        safe_up(); notify_android("start" if clock_cfg.get("bg_keep_alive", True) else "stop"); asyncio.create_task(fetch_dialogs())

    saved_data = load_json(LIC_FILE, {})
    saved = str(saved_data.get("key", "")).strip()
    if saved:
        s, m, _, u, plan = await check_license(saved, did)
        if s == "OUTDATED": show_update(m, u); return
        if s == "OK":
            st["plan"] = plan
            save_json(LIC_FILE, {"key": saved, "plan": plan})
            await after_lic(); return
        try: os.remove(LIC_FILE)
        except Exception: pass
        show_license(m); return
    show_license()

if hasattr(ft, "run"): ft.run(main)
else: ft.app(target=main)
# END_OF_V3X_MAIN
