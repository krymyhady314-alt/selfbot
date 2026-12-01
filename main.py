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

APP_VERSION, WEBSITE_URL, LICENSE_URL, CREATOR_ID = "4.1.0", "https://v3xsys.pages.dev/", "https://selfbot-license.krymyhady314.workers.dev", "@V3XSYS"
ADMIN_LOCK_PIN = "Hadi2026"

BG_GALAXY, BG_CARD, BG_INPUT = "#030306", "#0A0A12", "#12121D"
RED_PRIMARY, RED_DARK, RED_NEON, RED_LIGHT = "#DC2626", "#991B1B", "#FF1E42", "#EF4444"
BORDER_CRIMSON, BORDER_ACTIVE, TEXT_WHITE, TEXT_MUTED = "#450A0A", "#EF4444", "#FFFFFF", "#CBD5E1"
TEHRAN_TZ = datetime.timezone(datetime.timedelta(hours=3, minutes=30))

STORAGE_DIR = os.getenv("FLET_APP_STORAGE_DATA") or tempfile.gettempdir()
os.makedirs(STORAGE_DIR, exist_ok=True)
DEV_FILE, LIC_FILE, SESSION_PATH = os.path.join(STORAGE_DIR, "v3x_dev.txt"), os.path.join(STORAGE_DIR, "v3x_lic.json"), os.path.join(STORAGE_DIR, "v3x_splus")
SAVED_MSGS_FILE, CLOCK_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_saved_msgs.json"), os.path.join(STORAGE_DIR, "v3x_clock_cfg.json")
FWD_SESSION_PATH, FWD_META_FILE = os.path.join(STORAGE_DIR, "v3x_fwd_locked"), os.path.join(STORAGE_DIR, "v3x_fwd_meta.json")
CHAN_SCHED_FILE, GRP_BOT_FILE = os.path.join(STORAGE_DIR, "v3x_chan_sched.json"), os.path.join(STORAGE_DIR, "v3x_grp_bot.json")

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

async def to_list(res, timeout: float = 10.0) -> list:
    if res is None: return []
    if hasattr(res, "__aiter__"):
        out = []
        async for x in res:
            out.append(x)
            if len(out) >= 1200: break
        return out
    if inspect.isawaitable(res): res = await asyncio.wait_for(res, timeout=timeout)
    if res is None: return []
    if hasattr(res, "__aiter__"):
        out = []
        async for x in res:
            out.append(x)
            if len(out) >= 1200: break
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

def is_perm_denied(err_str: str) -> bool:
    low = (err_str or "").lower()
    if any(k in low for k in ("user_admin", "creator", "participant_id_invalid")):
        return False
    return any(k in low for k in ("chat_admin_required", "admin_rank", "right_forbidden", "forbidden", "403", "not_admin", "دسترسی", "ادمین نیستید"))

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
    fwd_meta = load_json(FWD_META_FILE, {"locked": False, "text": "", "interval_min": "5"})
    grp_bot_cfg = load_json(GRP_BOT_FILE, {"bot_id": "", "active_groups": []})
    rec_lock, clk_lock = asyncio.Lock(), asyncio.Lock()
    now_t = datetime.datetime.now(TEHRAN_TZ)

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
        "chan_target_id": "", "chan_target_title": "", "chan_clip_path": "", "chan_caption": "",
        "chan_date": now_t.strftime("%Y-%m-%d"), "chan_hour": now_t.strftime("%H"), "chan_min": now_t.strftime("%M"),
        "chan_tasks": load_json(CHAN_SCHED_FILE, []), "chan_status": "کانال و زمان انتشار را تنظیم کنید",
        "on_clip_picked_cb": None,
        "gbot_target_id": "", "gbot_target_title": "", "gbot_status": "گپ مورد نظر را انتخاب و تایید کنید",
        "fwd_setup_client": None, "fwd_setup_phone": "", "fwd_setup_hash": None, "fwd_setup_otp": False, "fwd_setup_2fa": False,
        "fwd_running": False, "fwd_cycle_count": 0, "fwd_status": "آماده شروع فوروارد خودکار",
    }

    file_picker = None
    def _on_file_picked(e):
        try:
            files = getattr(e, "files", None)
            if files and len(files) > 0:
                p = getattr(files[0], "path", None) or ""
                if p:
                    st["chan_clip_path"] = p
                    cb_fp = st.get("on_clip_picked_cb")
                    if callable(cb_fp): cb_fp(p)
        except Exception:
            pass

    if hasattr(ft, "FilePicker"):
        try:
            file_picker = ft.FilePicker(on_result=_on_file_picked)
            page.overlay.append(file_picker)
        except Exception:
            file_picker = None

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
        if st["turbo_running"] or st["multi_running"]: return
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
        if st["turbo_running"] or st["multi_running"] or st["kick_running"]: return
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

    async def get_dialogs_list(c, lim: int = 120) -> list:
        for mn in ("get_dialogs", "iter_dialogs", "get_chats"):
            fn = getattr(c, mn, None)
            if callable(fn):
                try:
                    items = await to_list(fn(limit=lim) if "limit" in inspect.signature(fn).parameters else fn())
                    if items: st["last_net_ok"] = time.monotonic(); return items
                except Exception: pass
        return []

    async def fetch_dialogs(lim: int = 120) -> list[dict]:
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

    async def get_export_invite_link(c, peer_cands: list) -> str:
        for p in peer_cands[:2]:
            for mn in ("export_chat_invite_link", "get_invite_link", "get_chat_invite_link"):
                fn = getattr(c, mn, None)
                if callable(fn):
                    try:
                        res = fn(p)
                        if inspect.isawaitable(res): res = await asyncio.wait_for(res, timeout=4.0)
                        lk = getattr(res, "link", None) or (res if isinstance(res, str) else "")
                        if lk and "http" in lk: return lk
                    except Exception: pass
            if callable(c):
                for mp, rname in (
                    ("splusthon.tl.functions.messages", "ExportChatInviteRequest"),
                    ("splusthon.tl.functions.channels", "GetFullChannelRequest"),
                    ("splusthon.tl.functions.messages", "GetFullChatRequest"),
                ):
                    try:
                        req = getattr(importlib.import_module(mp), rname, None)
                        if not req: continue
                        res = await asyncio.wait_for(c(req(abs(p) if (rname == "GetFullChatRequest" and isinstance(p, int)) else p)), timeout=4.0)
                        lk = getattr(res, "link", None) or getattr(getattr(getattr(res, "full_chat", None), "exported_invite", None), "link", None) or ""
                        if lk and "http" in lk: return lk
                    except Exception: pass
        return ""

    async def get_group_members(c, raw_cid: str, my_ids: set[str], msg_fallback_lim: int = 80, fetch_all: bool = False) -> tuple[list, list]:
        if not my_ids:
            raise RuntimeError("شناسه اکانت شما دریافت نشد؛ برای جلوگیری از لفت خوردن عملیات متوقف شد.")
        cands = await get_peer_candidates(c, raw_cid)
        raw_users = []
        max_cap = 1500 if fetch_all else 200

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

        for p_cand in cands[:2]:
            for mn in base_methods + dyn_methods:
                fn = getattr(c, mn, None)
                if not callable(fn): continue
                sig = inspect.signature(fn).parameters
                call_variants = []
                if "limit" in sig:
                    call_variants.append(lambda f=fn, p=p_cand: f(p, limit=max_cap))
                call_variants.append(lambda f=fn, p=p_cand: f(p))

                for caller in call_variants:
                    try:
                        res = caller()
                        if inspect.isawaitable(res):
                            res = await asyncio.wait_for(res, timeout=8.0)
                        u_list = getattr(res, "users", None) if not isinstance(res, dict) else res.get("users")
                        items = u_list if (isinstance(u_list, list) and u_list) else await to_list(res, timeout=8.0)
                        if items:
                            raw_users.extend(items)
                            break
                    except Exception as ex:
                        if is_perm_denied(str(ex)): raise ex
                if raw_users: break
            if raw_users: break

        if not raw_users and callable(c):
            for p_cand in cands[:2]:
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
                            flt_cls = getattr(t_mod, "ChannelParticipantsRecent", None)
                            if flt_cls:
                                offset = 0
                                while offset < max_cap:
                                    res = await asyncio.wait_for(c(req_cls(p_cand, flt_cls(), offset, 200, 0)), timeout=8.0)
                                    u_list = getattr(res, "users", None)
                                    items = u_list if (isinstance(u_list, list) and u_list) else await to_list(res)
                                    if not items: break
                                    raw_users.extend(items)
                                    if len(items) < 180 or not fetch_all: break
                                    offset += len(items)
                        elif rname == "GetFullChatRequest" and isinstance(p_cand, int):
                            res = await asyncio.wait_for(c(req_cls(abs(p_cand))), timeout=8.0)
                            u_list = getattr(res, "users", None)
                            items = u_list if (isinstance(u_list, list) and u_list) else await to_list(res)
                            if items: raw_users.extend(items)
                        else:
                            res = await asyncio.wait_for(c(req_cls(p_cand)), timeout=8.0)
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
            p_cand = cands[0] if cands else raw_cid
            recent = await get_msgs_list(c, p_cand, msg_fallback_lim)
            for m in recent:
                if getattr(m, "post", False) or getattr(m, "out", False): continue
                snd = getattr(m, "sender", None)
                uid_str = extract_uid(snd) or extract_uid(getattr(m, "sender_id", None)) or extract_uid(getattr(m, "from_id", None))
                if not uid_str or uid_str in skip_ids or uid_str in seen: continue
                if snd is not None and is_self_obj(snd, my_ids): continue
                seen.add(uid_str)
                members.append(snd if snd is not None else (int(uid_str) if uid_str.isdigit() else uid_str))

        return members, cands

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

    async def send_channel_post(c, raw_cid: str, clip_path: str, caption: str) -> tuple[bool, str]:
        try:
            await ensure_online(c, False)
            peer = await resolve_peer(c, raw_cid)
            cap = (caption or "").strip()
            cp = (clip_path or "").strip()
            if cp and os.path.exists(cp):
                sfile = getattr(c, "send_file", None) or getattr(c, "send_media", None) or getattr(c, "send_video", None)
                if callable(sfile):
                    try:
                        r = sfile(peer, cp, caption=cap)
                        if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=45.0)
                        return True, "کلیپ و متن در کانال منتشر شد ✅"
                    except TypeError:
                        r = sfile(peer, cp)
                        if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=45.0)
                        if cap:
                            await send_pipeline_msg(c, peer, raw_cid, cap)
                        return True, "کلیپ و متن در کانال منتشر شد ✅"
            if cap:
                ok = await send_pipeline_msg(c, peer, raw_cid, cap)
                return (True, "پست متنی در کانال منتشر شد ✅") if ok else (False, "خطا در ارسال پیام به کانال")
            return False, "کلیپ یا متنی برای انتشار وارد نشده است."
        except Exception as ex:
            return False, f"خطا: {ex}"

    async def process_channel_schedules(c):
        if not st["chan_tasks"]:
            return
        now_dt = datetime.datetime.now(TEHRAN_TZ)
        changed = False
        for task in st["chan_tasks"]:
            if task.get("status") != "pending":
                continue
            try:
                due_ts = float(task.get("due_ts", 0))
                if due_ts > 0 and now_dt.timestamp() >= due_ts:
                    task["status"] = "running"
                    ok, info_msg = await send_channel_post(c, task["channel_id"], task.get("clip_path", ""), task.get("caption", ""))
                    task["status"] = "done" if ok else "failed"
                    task["result"] = info_msg
                    changed = True
                    log(f"📢 بات کانال ({task.get('channel_title', '')}): {info_msg}", "#10B981" if ok else RED_NEON)
            except Exception as ex:
                task["status"] = "failed"
                task["result"] = str(ex)
                changed = True
        if changed:
            save_json(CHAN_SCHED_FILE, st["chan_tasks"])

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
                    if att == 1 and not (st["turbo_running"] or st["multi_running"] or st["kick_running"]): await ensure_online(c, True)
                    else: log(f"خطای ساعت: {ex}", RED_NEON)

    async def start_bg(c):
        if st["bg_started"]: return
        st["bg_started"] = True
        async def _tick(r, w):
            try: await asyncio.wait_for(r.read(256), timeout=1.0); w.write(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nOK"); await w.drain(); w.close()
            except Exception: pass
            if clock_cfg.get("enabled"): asyncio.create_task(sync_clock(c, False))
            asyncio.create_task(process_channel_schedules(c))
        try: await asyncio.start_server(_tick, "127.0.0.1", 48392)
        except Exception: pass
        async def _loop():
            while st["client"] is not None:
                try:
                    if clock_cfg.get("enabled"): await sync_clock(c, False)
                    await process_channel_schedules(c)
                except Exception: pass
                await asyncio.sleep(5.0)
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
        page.add(ft.Container(bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.2, BORDER_ACTIVE), content=ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("V3X SELFBOT", size=22, weight=ft.FontWeight.BOLD, color=RED_NEON), ft.Text(f"نسخه {APP_VERSION} | پرو و آلترا هوشمند", size=12, color=TEXT_MUTED), db, cb, kb, btn, inf])), footer_box()); safe_up()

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
        if not is_ultra and st["active_tab"] in ("kick", "auto_fwd"):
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
                for it in lst[:40]:
                    cid, title = it["id"], it["title"]; sel = cid in st["selected_targets"] or st["active_target"] == cid
                    bdg = "👤 پی‌وی" if it["kind"] == "pv" else ("📢 کانال" if it["kind"] == "channel" else "👥 گپ")
                    cc.controls.append(ft.Container(padding=ft.Padding.all(8), border_radius=ft.BorderRadius.all(9), ink=True, bgcolor="#1C0A10" if sel else BG_INPUT, border=ft.Border.all(1.5 if sel else 1, RED_NEON if sel else BORDER_CRIMSON), on_click=bind_async(_clk_c, cid, title), content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Column(spacing=1, expand=True, controls=[ft.Text(title, size=13, weight=ft.FontWeight.W_600, color=TEXT_WHITE), ft.Text(f"{bdg} | {cid}", size=11, color=TEXT_MUTED)]), ft.Text("✅" if sel else "انتخاب", size=12, color=RED_NEON if sel else "#64748B")])))

            async def _flt(e, m: str):
                st["chat_filter"] = m
                fa.bgcolor, fp.bgcolor, fg.bgcolor = (RED_PRIMARY if m == "all" else BG_INPUT), (RED_PRIMARY if m == "pv" else BG_INPUT), (RED_PRIMARY if m == "group" else BG_INPUT)
                draw_c(); safe_up()
            async def _rel(e): log("در حال دریافت چت‌ها...", RED_LIGHT); r = await fetch_dialogs(120); draw_c(); log(f"{len(r)} چت بارگذاری شد ✅", "#10B981")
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
        # تب ۴: بات کانال (زمان‌بندی پست کلیپ و متن)
        # ==========================================
        def build_chan_bot():
            ch_col = ft.Column(spacing=5, height=130, scroll=ft.ScrollMode.AUTO)
            sel_ch_lbl = ft.Text(
                f"📢 کانال انتخاب‌شده: {st['chan_target_title']} ({st['chan_target_id']})" if st["chan_target_id"] else "⚠️ ابتدا یک کانال از لیست زیر انتخاب کنید",
                size=12, color="#10B981" if st["chan_target_id"] else "#F59E0B", weight=ft.FontWeight.W_600,
            )
            clip_lbl = ft.Text(
                f"🎬 فایل انتخاب‌شده: {os.path.basename(st['chan_clip_path'])}" if st["chan_clip_path"] else "🎬 کلیپی انتخاب نشده (می‌توانید فقط متن یا کلیپ+متن بگذارید)",
                size=11, color="#10B981" if st["chan_clip_path"] else TEXT_MUTED,
            )
            st["on_clip_picked_cb"] = lambda p: (
                setattr(clip_lbl, "value", f"🎬 فایل انتخاب‌شده: {os.path.basename(p)}"),
                setattr(clip_lbl, "color", "#10B981"),
                safe_up(),
            )
            cap_in = ft.TextField(
                label="متن پست یا کپشن زیر کلیپ",
                value=st["chan_caption"],
                multiline=True,
                min_lines=2,
                max_lines=4,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
                on_change=lambda e: st.update({"chan_caption": e.control.value or ""}),
            )
            date_in = ft.TextField(
                label="تاریخ انتشار (YYYY-MM-DD)",
                value=st["chan_date"],
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
                expand=True,
                on_change=lambda e: st.update({"chan_date": (e.control.value or "").strip()}),
            )
            hour_in = ft.TextField(
                label="ساعت (0-23)",
                value=st["chan_hour"],
                keyboard_type=ft.KeyboardType.NUMBER,
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_ACTIVE,
                expand=True,
                on_change=lambda e: st.update({"chan_hour": (e.control.value or "").strip()}),
            )
            min_in = ft.TextField(
                label="دقیقه (0-59)",
                value=st["chan_min"],
                keyboard_type=ft.KeyboardType.NUMBER,
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_ACTIVE,
                expand=True,
                on_change=lambda e: st.update({"chan_min": (e.control.value or "").strip()}),
            )
            c_stat = ft.Text(st["chan_status"], size=12, color="#10B981")
            q_col = ft.Column(spacing=5)

            def draw_channels():
                ch_col.controls.clear()
                chans = [x for x in st["dialogs"] if x["kind"] == "channel"]
                if not chans:
                    msg = "⏳ در حال دریافت لیست کانال‌ها..." if st["dialogs_loading"] else "کانالی یافت نشد. دکمه بروزرسانی را بزنید."
                    ch_col.controls.append(ft.Text(msg, size=12, color=TEXT_MUTED))
                    return
                for it in chans[:30]:
                    cid, title = it["id"], it["title"]
                    sel = st["chan_target_id"] == cid
                    ch_col.controls.append(ft.Container(
                        padding=ft.Padding.symmetric(horizontal=8, vertical=7),
                        border_radius=ft.BorderRadius.all(8),
                        ink=True,
                        bgcolor="#0C1F1A" if sel else BG_INPUT,
                        border=ft.Border.all(1.5 if sel else 1, "#10B981" if sel else BORDER_CRIMSON),
                        on_click=bind_async(_pick_chan, cid, title),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text(f"📢 {title}", size=13, weight=ft.FontWeight.W_600, color=TEXT_WHITE, expand=True, max_lines=1),
                            ft.Text("✅ انتخاب‌شده" if sel else "انتخاب کانال", size=11, color="#10B981" if sel else "#64748B"),
                        ]),
                    ))

            async def _pick_chan(e, cid: str, title: str):
                st.update({"chan_target_id": cid, "chan_target_title": title})
                sel_ch_lbl.value, sel_ch_lbl.color = f"📢 کانال انتخاب‌شده: {title} ({cid})", "#10B981"
                draw_channels()
                safe_up()

            def draw_queue():
                q_col.controls.clear()
                if not st["chan_tasks"]:
                    q_col.controls.append(ft.Text("صف زمان‌بندی خالی است.", size=12, color=TEXT_MUTED))
                    return
                for idx, tk_item in enumerate(st["chan_tasks"]):
                    stt = tk_item.get("status", "pending")
                    badge = "✅ منتشر شد" if stt == "done" else ("❌ خطا" if stt == "failed" else "⏳ در صف")
                    b_col = "#10B981" if stt == "done" else (RED_NEON if stt == "failed" else "#F59E0B")
                    has_clip = "🎬 کلیپ + " if tk_item.get("clip_path") else "📝 "
                    del_b, _ = make_btn("حذف", bind_async(_del_task, idx), color=RED_NEON, kind="text")
                    q_col.controls.append(ft.Container(
                        padding=ft.Padding.all(8),
                        border_radius=ft.BorderRadius.all(8),
                        bgcolor=BG_INPUT,
                        border=ft.Border.all(1, BORDER_CRIMSON),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Column(spacing=2, expand=True, controls=[
                                ft.Text(f"{badge} | 📢 {tk_item.get('channel_title', '')} | 🕒 {tk_item.get('when_str', '')}", size=11, color=b_col, weight=ft.FontWeight.BOLD),
                                ft.Text(f"{has_clip}{(tk_item.get('caption') or 'بدون متن')[:45]}", size=12, color=TEXT_WHITE, max_lines=1),
                            ]),
                            del_b,
                        ]),
                    ))

            async def _del_task(e, idx: int):
                if 0 <= idx < len(st["chan_tasks"]):
                    st["chan_tasks"].pop(idx)
                    save_json(CHAN_SCHED_FILE, st["chan_tasks"])
                    draw_queue()
                    safe_up()

            async def _pick_file(e):
                if file_picker is not None:
                    try:
                        r = file_picker.pick_files(allow_multiple=False)
                        if inspect.isawaitable(r): await r
                    except Exception as ex:
                        c_stat.value, c_stat.color = f"خطا در باز کردن فایل‌ها: {ex}", RED_NEON; safe_up()
                else:
                    c_stat.value, c_stat.color = "انتخابگر فایل در این نسخه پشتیبانی نشد.", "#F59E0B"; safe_up()

            async def _clr_clip(e):
                st["chan_clip_path"] = ""
                clip_lbl.value, clip_lbl.color = "🎬 کلیپی انتخاب نشده است", TEXT_MUTED
                safe_up()

            async def _quick_time(e, add_mins: int):
                dt = datetime.datetime.now(TEHRAN_TZ) + datetime.timedelta(minutes=add_mins)
                st["chan_date"] = dt.strftime("%Y-%m-%d")
                st["chan_hour"] = dt.strftime("%H")
                st["chan_min"] = dt.strftime("%M")
                date_in.value, hour_in.value, min_in.value = st["chan_date"], st["chan_hour"], st["chan_min"]
                safe_up()

            async def _add_schedule(e):
                cid = st["chan_target_id"]
                if not cid:
                    c_stat.value, c_stat.color = "❌ ابتدا یک کانال انتخاب کنید!", RED_NEON; safe_up(); return
                cap = (cap_in.value or "").strip()
                cp = (st["chan_clip_path"] or "").strip()
                if not cap and not cp:
                    c_stat.value, c_stat.color = "❌ حداقل یک کلیپ یا متن وارد کنید!", RED_NEON; safe_up(); return
                try:
                    d_parts = [int(x) for x in (date_in.value or "").strip().split("-")]
                    hh = max(0, min(23, int(hour_in.value or 0)))
                    mm = max(0, min(59, int(min_in.value or 0)))
                    target_dt = datetime.datetime(d_parts[0], d_parts[1], d_parts[2], hh, mm, tzinfo=TEHRAN_TZ)
                except Exception:
                    c_stat.value, c_stat.color = "❌ فرمت تاریخ یا ساعت نامعتبر است (مثال: 2026-12-01).", RED_NEON; safe_up(); return

                when_str = target_dt.strftime("%Y-%m-%d %H:%M")
                st["chan_tasks"].append({
                    "channel_id": cid,
                    "channel_title": st["chan_target_title"] or cid,
                    "clip_path": cp,
                    "caption": cap,
                    "when_str": when_str,
                    "due_ts": target_dt.timestamp(),
                    "status": "pending",
                })
                save_json(CHAN_SCHED_FILE, st["chan_tasks"])
                st["chan_clip_path"] = ""
                st["chan_caption"] = ""
                cap_in.value = ""
                clip_lbl.value, clip_lbl.color = "🎬 کلیپی انتخاب نشده است", TEXT_MUTED
                c_stat.value, c_stat.color = f"✅ فعالیت برای زمان {when_str} در صف بات کانال ثبت شد!", "#10B981"
                draw_queue()
                safe_up()

            async def _rel_chans(e):
                c_stat.value, c_stat.color = "⏳ در حال بروزرسانی کانال‌ها...", "#F59E0B"; safe_up()
                await fetch_dialogs(120)
                draw_channels()
                c_stat.value, c_stat.color = "✅ لیست کانال‌ها بروزرسانی شد.", "#10B981"; safe_up()

            st["on_dlg_cb"] = lambda: (draw_channels(), safe_up())
            rch_b, _ = make_btn("🔄 بروزرسانی کانال‌ها", _rel_chans, height=36, expand=True)
            pf_b, _ = make_btn("🎬 انتخاب کلیپ / ویدیو", _pick_file, bgcolor=RED_DARK, height=38, expand=True)
            cf_b, _ = make_btn("✖️ حذف کلیپ", _clr_clip, color=RED_NEON, kind="text")
            qt1, _ = make_btn("+۱۰ دقیقه", bind_async(_quick_time, 10), bgcolor=BG_INPUT, height=32, expand=True)
            qt2, _ = make_btn("+۱ ساعت", bind_async(_quick_time, 60), bgcolor=BG_INPUT, height=32, expand=True)
            qt3, _ = make_btn("فردا همین ساعت", bind_async(_quick_time, 1440), bgcolor=BG_INPUT, height=32, expand=True)
            add_q_b, _ = make_btn("➕ ثبت در صف زمان‌بندی بات کانال", _add_schedule, height=44)
            draw_channels()
            draw_queue()

            return ft.Column(spacing=8, controls=[
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text("📢 بات مدیریت و زمان‌بندی کانال", size=15, weight=ft.FontWeight.BOLD, color=RED_NEON),
                            rch_b,
                        ]),
                        sel_ch_lbl,
                        ch_col,
                        ft.Row(spacing=6, controls=[pf_b, cf_b]),
                        clip_lbl,
                        cap_in,
                        ft.Row(spacing=5, controls=[date_in, hour_in, min_in]),
                        ft.Row(spacing=5, controls=[qt1, qt2, qt3]),
                        add_q_b,
                        c_stat,
                    ]),
                ),
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON),
                    content=ft.Column(spacing=6, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Text("📋 صف فعالیت‌های زمان‌بندی‌شده کانال", size=13, weight=ft.FontWeight.BOLD, color=RED_LIGHT),
                        q_col,
                    ]),
                ),
            ])

        # ==========================================
        # تب ۵: بات مدیریت گپ (عضویت خودکار اکانت بات در گپ خصوصی با لینک + ادمین خودکار با تگ bot)
        # ==========================================
        # تب ۵: بات مدیریت گپ (کد تست‌شده ۱۰۰٪: عضویت در گپ خصوصی + ادمین خودکار با تگ bot)
        # ==========================================
        # تب ۵: بات مدیریت گپ (کپی دقیق کد تست‌شده ۱۰۰٪ در ترموکس)
        # ==========================================
        # تب ۵: بات مدیریت گپ (۱۰۰٪ خودکار با اکانت از پیش ثبت‌شده + عضویت و ادمین با تگ bot)
        # ==========================================
        # تب ۵: بات مدیریت گپ (۱۰۰٪ خودکار با اکانت از پیش ثبت‌شده + عضویت و ادمین با تگ bot)
        # ==========================================
        def build_group_bot():
            import base64 as _b64
            from splusthon import SoroushClient as _SClient

            EMBEDDED_GBOT_B64 = "U1FMaXRlIGZvcm1hdCAzABAAAQEAQCAgAAAAEAAAAAcAAAAAAAAAAAAAAAUAAAAEAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAC6Vyg0NUAAGCtoAD7IOfg1YC98NGwraAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAggIGBxclJQGDR3RhYmxldXBkYXRlX3N0YXRldXBkYXRlX3N0YXRlB0NSRUFURSBUQUJMRSB1cGRhdGVfc3RhdGUgKAogICAgICAgICAgICAgICAgICAgIGlkIGludGVnZXIgcHJpbWFyeSBrZXksCiAgICAgICAgICAgICAgICAgICAgcHRzIGludGVnZXIsCiAgICAgICAgICAgICAgICAgICAgcXRzIGludGVnZXIsCiAgICAgICAgICAgICAgICAgICAgZGF0ZSBpbnRlZ2VyLAogICAgICAgICAgICAgICAgICAgIHNlcSBpbnRlZ2VyCiAgICAgICAgICAgICAgICApgjkEBxchIQGEPXRhYmxlc2VudF9maWxlc3NlbnRfZmlsZXMFQ1JFQVRFIFRBQkxFIHNlbnRfZmlsZXMgKAogICAgICAgICAgICAgICAgICAgIG1kNV9kaWdlc3QgYmxvYiwKICAgICAgICAgICAgICAgICAgICBmaWxlX3NpemUgaW50ZWdlciwKICAgICAgICAgICAgICAgICAgICB0eXBlIGludGVnZXIsCiAgICAgICAgICAgICAgICAgICAgaWQgaW50ZWdlciwKICAgICAgICAgICAgICAgICAgICBoYXNoIGludGVnZXIsCiAgICAgICAgICAgICAgICAgICAgcHJpbWFyeSBrZXkobWQ1X2RpZ2VzdCwgZmlsZV9zaXplLCB0eXBlKQogICAgICAgICAgICAgICAgKTMFBhdHIQEAaW5kZXhzcWxpdGVfYXV0b2luZGV4X3NlbnRfZmlsZXNfMXNlbnRfZmlsZXMGAAAACAAAAACCIwMHFx0dAYQZdGFibGVlbnRpdGllc2VudGl0aWVzBENSRUFURSBUQUJMRSBlbnRpdGllcyAoCiAgICAgICAgICAgICAgICAgICAgaWQgaW50ZWdlciBwcmltYXJ5IGtleSwKICAgICAgICAgICAgICAgICAgICBoYXNoIGludGVnZXIgbm90IG51bGwsCiAgICAgICAgICAgICAgICAgICAgdXNlcm5hbWUgdGV4dCwKICAgICAgICAgICAgICAgICAgICBwaG9uZSBpbnRlZ2VyLAogICAgICAgICAgICAgICAgICAgIG5hbWUgdGV4dCwKICAgICAgICAgICAgICAgICAgICBkYXRlIGludGVnZXIKICAgICAgICAgICAgICAgICmCMQIHFx0dAYQ1dGFibGVzZXNzaW9uc3Nlc3Npb25zA0NSRUFURSBUQUJMRSBzZXNzaW9ucyAoCiAgICAgICAgICAgICAgICAgICAgZGNfaWQgaW50ZWdlciBwcmltYXJ5IGtleSwKICAgICAgICAgICAgICAgICAgICBzZXJ2ZXJfYWRkcmVzcyB0ZXh0LAogICAgICAgICAgICAgICAgICAgIHBvcnQgaW50ZWdlciwKICAgICAgICAgICAgICAgICAgICBhdXRoX2tleSBibG9iLAogICAgICAgICAgICAgICAgICAgIHRha2VvdXRfaWQgaW50ZWdlciwKICAgICAgICAgICAgICAgICAgICB0bXBfYXV0aF9rZXkgYmxvYgogICAgICAgICAgICAgICAgKUwBBhcbGwFxdGFibGV2ZXJzaW9udmVyc2lvbgJDUkVBVEUgVEFCTEUgdmVyc2lvbiAodmVyc2lvbiBpbnRlZ2VyIHByaW1hcnkga2V5KQ0AAAABD/wAD/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIIAgANAAAAAQ7hAA7hAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIIcAwgAMQKEDAwMaW0tc2VydmVyLnNwbHVzLmlyAbsXgcGBXzDp/6yXgLLI9cWfk1w7723INbSyyw1DydxaT1kjg9ZiicaSZWsEGjc5mXeu85MX3Y3yUHabhJAn93lfjQwuQsvFXhte7XISBTyhYEdHosGBQJt4HogAXxZ64jOqMRl8hbyj+8yp/tW0gTqVal7ijCdrin6Jt+WvP2J/KFY66hdRbsPgJHfAhXp6zo1kV//6JIPECMrGN9BfVRVDvTxvlN9XRFcsZFhbt1LaCOgdUSvMOx74L712P3tX/snhR5dGKRwZs2PKZDaseEiF7giMHwTX1scvfKb/ypo+fqy85HwxuKrlaPRymArj8AUJTs0vkRxAErKCOGYONoTxDQAAADgFEQAPiw77DtsPXA8aDigOlg5HD7MHtQjCB5UMCwvBDVcFkQ36CuwG8QU7ClsICQvsCOIFEQuGCEwFZguhBmMNkQw/DOgF0AkYDbMJ9A3OCDQH6gmmBksLFAdeBzQKowyEC1cPxAaNBq8KEA0tCWAIcAiXAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACWggfsiBwAGHw0fBFC0Hu2m1gICYWdob19hbWluQWdobyBBbWluaw6azSaZ6MAsBwAGAAUnBC7OWReJCgICAOZ7ywr9TWVtYmVyIDpbbTRzXWsOms0moOviMQcABhcNKQQUisfXDFMCAmJhX3JpLfCdkanhtZfht5LhsLBrDprNOpOEhnIHAAYZDU8E1tF80q2vAgJhZGxpZmXwnZeU8J2XpfCdl5zwnZeU8J2XofCfmYLigI3ihpTvuI9rDprNdqGeiFwIAAYbDYFDBJhTmgrBVgICYXp6MDAxNeKAjE3MtM2EzL7MvsynzZzMnc2NzLnMmM2FYcy1zI3NoMyOzZnMvMyvzKjMmXnMt82dzJHMvsyTzI7Mlc2MzK7NnGHMtsyGzYzMmsybzZvMvsyEzYTNksy8zKNrDprNE6Hgz2kHAAYAAAAEckk0cdu9AgJrDprNJaD+gzgHAAYXDScEcts4bd+8AgJzXzkxOSAo4py34oC/4py3KSBrDprNHaHzr3oHAAYADSEEY5vWggUmAgLigIxSaWNoYXJkaw6azT2h88Y5BwAGJQ1JBCt7Fgug1QICdGl6aWlpaWlpbW9sTWFoeWEgKNmF2YfbjNinINiq24zYstuM24wp4pmSaw6azT6W4PIqBwAGHQ1TBHjA+qzcEQICaGFuem9fZGwuICDqp4HgvJLigKJPcGl1bSBhbmQgc2Fw4oCi4LyS6qeCLmsOms0loeqDPwcABikNFQSG22BerIACAmRlbF9zaGthc3RlXzAwLi4uLmsOms0yoeeSTQcABgANSwTorMErxVQCAl9UTSDCpiBGUWJlcnNyZWvilIrYsdmI2KLZhtuM2ZBrDprNG4im/hwHAAYADR0E0rwgk654AgLZhtqv24zZhmsOms0xm89BBwAGIw0zBGpi8dshXAICaWFtaW5zaGFyaWbYp9mF24zZhiDYtNix24zZgduMaw6azRqh1NNkBwAGAA0bBEjbxmAdagICTyBsaXZlbmsOms0mnZ/SSAcABh0NIwSFHRgWPTACAm1paGd0cnh54oCMICAgICAgICBrDprNE6HS/wYHAAYAAAAE6OJRg5LRAgJrDprNH6Djp0sHAAYADSUEisWifNdVAgJOYWZhcyBzaXN0ZXJrDprNIqH6hCAHAAYABR8EeuSq2EeXAgIA5kyX9LTaryA6W200c11rDprNJqH8gSsHAAYADTMEgN30ftklAgLYr9uM2KzbjOKAjNqp2KfZhNinaw6azRyvtigHAAYADR8Eh6bjqWviAgLYs9ix2YjYtCtrDprNMZ6V2S4HAAYZDT0EweaH5NGoAgJtc2Fpc2jZhdit2YXYryAg8J+YlPCfmJTimaXvuI9rDprNQ6Gl80oHAAYtDU0Eny7/unHUAgJvZmZpY2lhbF9lcWJhbF8x2KfYsiDZhdix2q8g2KjYsdqv2LTYqtmF8J+WpPCfmJRrDprNQaH48lgHAAYXDV8E1eYZjbkFAgJ2M3hzeeKAjCDigIwg4oCMIOKAjCDigIwg4oCMIPCdn4/wnZ+POvCdn5LwnZ+Paw6azUmh2YRyBwAGAA15BHceYc18BwIC4oCM2KrhqZvYtdiv2YLigIzahti02YXbgdin24zhrqvhnJTdgSDYr9mP2K7Yqtix2YXwn6uCaw6azRehvPg8BwAGAA0VBBE0J61kMQIC8J+OgGsOms1GofT1IwcABgANcwTvO5lr5R4CAtqp2YUg2YXbjNmA2KfZhSAgfCAi55qu6qSs6qSs6qSs6qSs6qSs6qSs6qSs6qSs5YygImsOms1Dmr6RMQcABh0NXQQwTJRXQpcCAmRyb2cyMDEw4pyv8J2Qi/CdkITwnZCO8J2QjfCdkJgv2qnYp9i02KjZhduM2LHZhWsOms1Eoe23IgcABgANbwQBr/tcluECAkF1cmVs4oCMINmF2LnYr9mHINmIINiz2LHYr9ix2K8g2LHZiCDar9in24zbjNiv2YVrDprNI5aQ6loHAAYbDR8ECk+9Tmx/AgJtcnRhamlpTXIgVGFqbWlyaw6azT6h5tplBwAGAA1jBG9AC8dHtQIC2KrhqZvYtdiv2YLigIzahti02YXbgdin24zhrqvhnJTdgSDZvtiz2LHZhWsOms0qofCLOAcABgANOwTA5kk+QokCAgrwnZG6zpvwnZGv8J2Rq/CdkbbwnZG+aw6azRagzNlGBwAGAA0TBOPk5QBD1AIC4oCMaw6azRug9N1RBwAGAA0dBJHpOFgujwIC2YXbjNmG2KdrDprNJpGVgz8HAAYABScEHCcOlGnwAgIA5nvLCvNNZW1iZXIgOlttNHNdaw6azRqd7984BwAGAA0bBDZ5LjNaRQICT25FIEV5RWsOms0vjq+LFQcABh0NNQRbGzpThJkCAmFybWluY2hv8J2TkPCdk7vwnZO28J2TsvCdk7drDprNQKGAoCYHAAYpDUsE43nkTlcjAgJtbW1tbW1tbTg5ODluZEF1cmVs2YbbjNiz2KrZhSDYqtqp2LMg2YbYr9uM2K9rDprNX6HuikUIAAYADYEjBCe7JVGJ7gIC4pyvIPCdlarwnZWS8J2VnvCdlZLwnZWU8J2VmSDwnZWc8J2VoPCdlZvwnZWn8J2VkvCdlZ3wnZWaIOKcryDaqdmFINmF24zYp9mFaw6azUChhK0CBwAGHQ1XBAWYq276PAICaGZoZ2p1Z2rYtNmP2YDZj9mA2Y/Zj9mA2Y/You+uqSDZvtmP2pvZgCzZgNixaw6azSWh+LN3BwAGKQ0VBIV6rbjTIAICcmFoYWFhYV8xMzkwMDBSYWhhaw6azTWR/v0kBwAGIw07BPGvAN0fsgICc3BsdXNfb2ZmZXLZvtuM2LTZhtmH2KfYryDZiNuM2pjZh2sOms0doYCcWQcABhsNEwT1iD6KhMUCAnJhX2hhaWnigIxrDprNFqGt6lsHAAYADRMEeVd9VI6OAgLimp1rDprNJ6HOqDEHAAYZBR0EMYNU0XQ+AgJ2M3hzeXMA5kwz9AJNb2158J+qu2sOms0ploHQVQcABisNGwQuUUpetTUCAnN1cHBvcnRfc2VsZnNhelVua25vd25rDprNFf////G5p6bE/wcABgAAEQTBScHy1ckCAtinaw6azUX////xua202hIHAAYjAFsELu5BEfvMAgJzb3JvdXNocGx1c9m+24zYp9mF4oCM2LHYs9in2YYg2LPYsdmI2LTigIzZvtmE2KfYs2sOms07////8bmnrIDTBwAGAABdBLkzvwUjnQIC4piGICDwnZWY8J2VoSDwnZWe8J2VkvCdlZfwnZWq8J2VkiAu8JKIlGsOms0W////8bmnn5BTBwAGAAATBJsbWSmXFwICRmZmaw6azRX////xuaefiToHAAYAABEENhK3evAUAgLYp2sOms04////8bmnpfJOBwAGJwA9BPjzS3NV+AICZmlsbXhiZGJkdXh4ddmB24zZhNmFINiz2YjYs9qp24wg8J+NkWsOms0l////8bmnpMhKBwAGAAAxBLIQJRGDTAICRmFrZSBsb3ZlIPCfjbfwn42+aw6azR7////xuaedna0HAAYhAA8EjLWkuWNLAgJzanNqc2tza2RrSGsOms0PAAcABAAAAAQEPGizaw6azjeh8dEzBwAGGwU7BMOt6DS+EwICdjN4X2JvdADme8sKhVYzWCB8IPCdn4/wnZ+XOvCdn5DwnZ+Uaw6azQ0AAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADQ/0AAgPZAAP+A+hD8oPZA+1D3kPjQ/gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABCMntYBBgACCAcIAJNB2sOms4m21A+Mrb8tBgABCAcIJEHaw6azibbUD4ytzUYGAAEIBwgUQdrDprOJttQQgqtuBgACCAcIBHVB2sOms4m21BCMos82BgACCAcIdzlB2sOms4m21BGMk94tBgADCAcIAJc4QdrDprOJttQPjLGkUwYAAQgHCAVB2sOms4m21AAAAAQGAAYACAgJCA=="
            GBOT_SESSION_PATH = os.path.join(STORAGE_DIR, "v3x_gbot_locked")
            GBOT_META_FILE = os.path.join(STORAGE_DIR, "v3x_gbot_meta.json")
            gbot_meta = load_json(GBOT_META_FILE, {"locked": True, "phone": "09919382149", "bot_title": "اکانت بات گپ", "bot_username": "", "bot_uid": ""})

            def _ensure_embedded_gbot_session() -> bool:
                sess_file = GBOT_SESSION_PATH + ".session"
                try:
                    if (not os.path.exists(sess_file) or os.path.getsize(sess_file) == 0) and EMBEDDED_GBOT_B64:
                        raw_b = _b64.b64decode(EMBEDDED_GBOT_B64)
                        if raw_b:
                            open(sess_file, "wb").write(raw_b)
                            gbot_meta["locked"] = True
                            save_json(GBOT_META_FILE, gbot_meta)
                except Exception:
                    pass
                return os.path.exists(sess_file) and os.path.getsize(sess_file) > 0

            _ensure_embedded_gbot_session()

            def _norm_gid(val) -> str:
                return re.sub(r"^-100", "", str(val or "").strip()).lstrip("-")

            st.setdefault("gbot_setup_client", None)
            st.setdefault("gbot_setup_phone", "")
            st.setdefault("gbot_setup_hash", None)
            st.setdefault("gbot_setup_otp", False)
            st.setdefault("gbot_setup_2fa", False)
            st.setdefault("gbot_invite_link", "")

            gb_pin_in = ft.TextField(
                label="رمز مدیریت (فقط برای تغییر اکانت)",
                password=True,
                can_reveal_password=True,
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
            )
            gb_phone_in = ft.TextField(
                label="شماره جدید اکانت بات گپ",
                value=st["gbot_setup_phone"],
                hint_text="0912... یا +1...",
                keyboard_type=ft.KeyboardType.PHONE,
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_ACTIVE,
            )
            gb_code_in = ft.TextField(
                label="کد تایید",
                hint_text="12345",
                visible=st["gbot_setup_otp"],
                keyboard_type=ft.KeyboardType.NUMBER,
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_ACTIVE,
            )
            gb_pw_in = ft.TextField(
                label="رمز دومرحله‌ای",
                password=True,
                can_reveal_password=True,
                visible=st["gbot_setup_2fa"],
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_ACTIVE,
            )
            gb_setup_stat = ft.Text("اکانت بات به‌طور پیش‌فرض متصل است.", size=11, color=TEXT_MUTED)

            async def _gb_send_otp(e):
                if (gb_pin_in.value or "").strip() != ADMIN_LOCK_PIN:
                    gb_setup_stat.value, gb_setup_stat.color = "❌ رمز مدیریت اشتباه است!", RED_NEON
                    safe_up()
                    return
                fmts = normalize_phone_formats(gb_phone_in.value or "")
                if not fmts:
                    gb_setup_stat.value, gb_setup_stat.color = "❌ شماره معتبر وارد کنید.", RED_NEON
                    safe_up()
                    return
                gb_setup_stat.value, gb_setup_stat.color = "⏳ در حال ارسال کد تایید...", "#F59E0B"
                safe_up()
                try:
                    if st["gbot_setup_client"] is not None:
                        try:
                            await st["gbot_setup_client"].disconnect()
                        except Exception:
                            pass
                    for fn in os.listdir(STORAGE_DIR):
                        if fn.startswith(os.path.basename(GBOT_SESSION_PATH)):
                            try:
                                os.remove(os.path.join(STORAGE_DIR, fn))
                            except Exception:
                                pass
                    gc = _SClient(GBOT_SESSION_PATH)
                    await asyncio.wait_for(gc.connect(), timeout=12.0)
                    res, used, last_ex = None, fmts[0], None
                    for ph in fmts:
                        try:
                            res = await asyncio.wait_for(gc.send_code_request(ph), timeout=10.0)
                            used = ph
                            break
                        except Exception as ex_p:
                            last_ex = ex_p
                    if res is None:
                        raise last_ex or RuntimeError("ارسال کد تایید ناموفق بود")
                    st.update({
                        "gbot_setup_client": gc,
                        "gbot_setup_phone": used,
                        "gbot_setup_hash": getattr(res, "phone_code_hash", None),
                        "gbot_setup_otp": True,
                        "gbot_setup_2fa": False,
                    })
                    gb_code_in.visible = True
                    gb_cf_b.visible = True
                    gb_setup_stat.value, gb_setup_stat.color = "✅ کد تایید ارسال شد.", "#10B981"
                except Exception as ex:
                    gb_setup_stat.value, gb_setup_stat.color = f"❌ خطا: {ex}", RED_NEON
                safe_up()

            async def _gb_confirm_otp(e):
                gc = st["gbot_setup_client"]
                if gc is None:
                    return
                code = (gb_code_in.value or "").strip()
                pwd = (gb_pw_in.value or "").strip()
                try:
                    if st["gbot_setup_2fa"]:
                        await asyncio.wait_for(gc.sign_in(password=pwd), timeout=10.0)
                    else:
                        await asyncio.wait_for(
                            gc.sign_in(phone=st["gbot_setup_phone"], code=code, phone_code_hash=st["gbot_setup_hash"]),
                            timeout=10.0,
                        )
                    b_title, b_uname, b_uid = "اکانت بات گپ", "", ""
                    try:
                        me_b = await asyncio.wait_for(gc.get_me(), timeout=6.0)
                        if me_b is not None:
                            b_title = f"{getattr(me_b, 'first_name', '') or ''} {getattr(me_b, 'last_name', '') or ''}".strip() or "اکانت بات گپ"
                            b_uname = str(getattr(me_b, "username", "") or "").strip().lstrip("@")
                            b_uid = str(getattr(me_b, "id", "") or "").strip()
                    except Exception:
                        pass
                    gbot_meta.update({"locked": True, "phone": st["gbot_setup_phone"], "bot_title": b_title, "bot_username": b_uname, "bot_uid": b_uid})
                    save_json(GBOT_META_FILE, gbot_meta)
                    try:
                        await gc.disconnect()
                    except Exception:
                        pass
                    st.update({"gbot_setup_client": None, "gbot_setup_otp": False, "gbot_setup_2fa": False})
                    gb_setup_box.visible = False
                    gb_locked_lbl.value = f"🔒 اکانت بات گپ: {b_title} — متصل و آماده (خودکار)"
                    gb_stat.value, gb_stat.color = "✅ اکانت بات گپ تغییر یافت و ثبت شد.", "#10B981"
                except Exception as ex:
                    if "password" in str(ex).lower() or "2fa" in str(ex).lower():
                        st["gbot_setup_2fa"] = True
                        gb_pw_in.visible = True
                        gb_setup_stat.value, gb_setup_stat.color = "رمز دومرحله‌ای را وارد کنید.", "#F59E0B"
                    else:
                        gb_setup_stat.value, gb_setup_stat.color = f"❌ خطا: {ex}", RED_NEON
                safe_up()

            async def _gb_toggle_setup(e):
                gb_setup_box.visible = not gb_setup_box.visible
                safe_up()

            gb_otp_b, _ = make_btn("📲 ارسال کد", _gb_send_otp, bgcolor=RED_DARK, height=36, expand=True)
            gb_cf_b, _ = make_btn("🔒 ثبت", _gb_confirm_otp, bgcolor="#059669", height=36, expand=True)
            gb_cf_b.visible = st["gbot_setup_otp"]

            gb_setup_box = ft.Container(
                visible=False,
                bgcolor=BG_CARD,
                padding=12,
                border_radius=ft.BorderRadius.all(12),
                border=ft.Border.all(1.2, "#F59E0B"),
                content=ft.Column(spacing=7, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                    ft.Text("🔐 تغییر اکانت بات مدیریت گپ", size=13, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                    gb_pin_in,
                    gb_phone_in,
                    gb_code_in,
                    gb_pw_in,
                    ft.Row(spacing=6, controls=[gb_otp_b, gb_cf_b]),
                    gb_setup_stat,
                ]),
            )

            gb_locked_lbl = ft.Text(
                "🔒 اکانت بات گپ: متصل و آماده (بدون نیاز به ثبت دستی)",
                size=12,
                weight=ft.FontWeight.BOLD,
                color="#10B981",
                expand=True,
            )
            gb_chg_b, _ = make_btn("تغییر", _gb_toggle_setup, color="#F59E0B", kind="text")
            gb_locked_badge = ft.Container(
                visible=True,
                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                border_radius=ft.BorderRadius.all(10),
                bgcolor="#0C1F1A",
                border=ft.Border.all(1.2, "#10B981"),
                content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[gb_locked_lbl, gb_chg_b]),
            )

            gb_col = ft.Column(spacing=5, height=145, scroll=ft.ScrollMode.AUTO)
            gb_link_in = ft.TextField(
                label="لینک دعوت گپ خصوصی (خودکار دریافت می‌شود)",
                value=st.get("gbot_invite_link", ""),
                hint_text="https://splus.ir/joing/...",
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
                on_change=lambda e: st.update({"gbot_invite_link": (e.control.value or "").strip()}),
            )
            sel_gb_lbl = ft.Text(
                f"🛡️ گپ انتخاب‌شده: {st['gbot_target_title']} ({st['gbot_target_id']})" if st["gbot_target_id"] else "⚠️ گپ مورد نظر را از لیست زیر انتخاب کنید",
                size=12, color="#10B981" if st["gbot_target_id"] else "#F59E0B", weight=ft.FontWeight.W_600,
            )
            gb_stat = ft.Text(st["gbot_status"], size=12, color="#10B981")
            act_col = ft.Column(spacing=5)

            async def _get_live_dialog_and_link(cli, raw_cid: str) -> tuple[object, str]:
                from splusthon.tl.functions.messages import (
                    ExportChatInviteRequest,
                    GetExportedChatInvitesRequest,
                    GetFullChatRequest,
                )
                from splusthon.tl.functions.channels import GetFullChannelRequest
                from splusthon.tl.types import InputUserSelf

                target_dlg = None
                target_norm = _norm_gid(raw_cid)
                async for d in cli.iter_dialogs(limit=100):
                    if _norm_gid(getattr(d, "id", "")) == target_norm:
                        target_dlg = d
                        break

                if target_dlg is not None:
                    ent = getattr(target_dlg, "entity", None)
                    inp = getattr(target_dlg, "input_entity", None) or ent or (int(raw_cid) if str(raw_cid).lstrip("-").isdigit() else raw_cid)
                else:
                    info = st["dialog_entities"].get(raw_cid, {})
                    ent = info.get("entity")
                    inp = info.get("input") or ent or (int(raw_cid) if str(raw_cid).lstrip("-").isdigit() else raw_cid)

                for obj in (ent, inp):
                    for attr in ("invite_link", "link", "join_link"):
                        v = getattr(obj, attr, None)
                        if isinstance(v, str) and "http" in v:
                            return inp, v.strip()

                for req_fn in (
                    lambda: cli(GetFullChannelRequest(inp)),
                    lambda: cli(GetFullChatRequest(abs(int(raw_cid)))) if str(raw_cid).lstrip("-").isdigit() else None,
                ):
                    try:
                        coro = req_fn()
                        if coro is None:
                            continue
                        full = await asyncio.wait_for(coro, timeout=5.0)
                        fc = getattr(full, "full_chat", None)
                        lk = getattr(getattr(fc, "exported_invite", None), "link", None)
                        if isinstance(lk, str) and "http" in lk:
                            return inp, lk.strip()
                    except Exception:
                        pass

                try:
                    invs = await asyncio.wait_for(
                        cli(GetExportedChatInvitesRequest(peer=inp, admin_id=InputUserSelf(), limit=5)),
                        timeout=5.0,
                    )
                    for iv in getattr(invs, "invites", []) or []:
                        lk = getattr(iv, "link", None)
                        if isinstance(lk, str) and "http" in lk:
                            return inp, lk.strip()
                except Exception:
                    pass

                try:
                    exp = await asyncio.wait_for(cli(ExportChatInviteRequest(peer=inp)), timeout=5.0)
                    lk = getattr(exp, "link", None)
                    if isinstance(lk, str) and "http" in lk:
                        return inp, lk.strip()
                except Exception:
                    pass

                return inp, ""

            def draw_gb_groups():
                gb_col.controls.clear()
                groups = [x for x in st["dialogs"] if x["kind"] == "group"]
                if not groups:
                    msg = "⏳ در حال دریافت گپ‌ها..." if st["dialogs_loading"] else "گپی یافت نشد."
                    gb_col.controls.append(ft.Text(msg, size=12, color=TEXT_MUTED))
                    return
                for it in groups[:35]:
                    cid, title = it["id"], it["title"]
                    sel = st["gbot_target_id"] == cid
                    gb_col.controls.append(ft.Container(
                        padding=ft.Padding.symmetric(horizontal=8, vertical=7),
                        border_radius=ft.BorderRadius.all(8),
                        ink=True,
                        bgcolor="#0C1F1A" if sel else BG_INPUT,
                        border=ft.Border.all(1.5 if sel else 1, "#10B981" if sel else BORDER_CRIMSON),
                        on_click=bind_async(_pick_gb_grp, cid, title),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text(f"👥 {title}", size=13, weight=ft.FontWeight.W_600, color=TEXT_WHITE, expand=True, max_lines=1),
                            ft.Text("✅ انتخاب‌شده" if sel else "انتخاب", size=11, color="#10B981" if sel else "#64748B"),
                        ]),
                    ))

            async def _pick_gb_grp(e, cid: str, title: str):
                st.update({"gbot_target_id": cid, "gbot_target_title": title})
                sel_gb_lbl.value, sel_gb_lbl.color = f"🛡️ گپ انتخاب‌شده: {title} ({cid})", "#10B981"
                draw_gb_groups()
                safe_up()
                try:
                    cli = get_client()
                    await ensure_online(cli, False)
                    _, lk = await _get_live_dialog_and_link(cli, cid)
                    if lk:
                        st["gbot_invite_link"] = lk
                        gb_link_in.value = lk
                        gb_stat.value, gb_stat.color = f"🔗 لینک دعوت خصوصی گپ دریافت شد: {lk}", "#10B981"
                        safe_up()
                except Exception:
                    pass

            def draw_active_gb():
                act_col.controls.clear()
                ag = grp_bot_cfg.get("active_groups", [])
                if not ag:
                    act_col.controls.append(ft.Text("هنوز گپی به بات مدیریت متصل نشده است.", size=12, color=TEXT_MUTED))
                    return
                for idx, item in enumerate(ag):
                    rem_b, _ = make_btn("لغو و خروج بات", bind_async(_remove_gb_grp, idx), color=RED_NEON, kind="text")
                    act_col.controls.append(ft.Container(
                        padding=ft.Padding.all(8),
                        border_radius=ft.BorderRadius.all(8),
                        bgcolor=BG_INPUT,
                        border=ft.Border.all(1, "#10B981"),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Column(spacing=1, expand=True, controls=[
                                ft.Text(f"🛡️ {item.get('title', '')}", size=12, weight=ft.FontWeight.BOLD, color=TEXT_WHITE),
                                ft.Text(f"انقضا و خروج خودکار بات: {item.get('expires_str', 'مطابق لایسنس')}", size=11, color="#10B981"),
                            ]),
                            rem_b,
                        ]),
                    ))

            async def _remove_gb_grp(e, idx: int):
                ag = grp_bot_cfg.get("active_groups", [])
                if 0 <= idx < len(ag):
                    removed = ag.pop(idx)
                    save_json(GRP_BOT_FILE, grp_bot_cfg)
                    draw_active_gb()
                    safe_up()
                    rem_cid = str(removed.get("id") or "")
                    if _ensure_embedded_gbot_session() and rem_cid:
                        gbc = None
                        try:
                            gbc = _SClient(GBOT_SESSION_PATH)
                            await asyncio.wait_for(gbc.connect(), timeout=10.0)
                            tgt = int(rem_cid) if rem_cid.lstrip("-").isdigit() else rem_cid
                            await asyncio.wait_for(gbc.delete_dialog(tgt), timeout=6.0)
                        except Exception:
                            pass
                        finally:
                            if gbc is not None:
                                try:
                                    await gbc.disconnect()
                                except Exception:
                                    pass
                    try:
                        lic_k = str(load_json(LIC_FILE, {}).get("key", "")).strip()
                        async with httpx.AsyncClient(timeout=10.0) as http:
                            await http.post(f"{LICENSE_URL.rstrip('/')}/api/group-bot/deactivate", json={"key": lic_k, "hwid": did, "group_id": rem_cid})
                    except Exception:
                        pass

            async def _activate_group_bot(e):
                from splusthon.tl.functions.messages import CheckChatInviteRequest, ImportChatInviteRequest
                from splusthon.tl.functions.channels import EditAdminRequest
                from splusthon.tl.types import ChatAdminRights

                _ensure_embedded_gbot_session()
                cid = st["gbot_target_id"]
                title = st["gbot_target_title"] or cid
                if not cid:
                    gb_stat.value, gb_stat.color = "❌ ابتدا یک گپ از لیست انتخاب کنید!", RED_NEON
                    safe_up()
                    return

                confirm_gb_btn.disabled = True
                gb_stat.value, gb_stat.color = "⏳ در حال دریافت لینک خصوصی و عضویت خودکار بات...", "#F59E0B"
                safe_up()
                gbc = None
                try:
                    cli = get_client()
                    await ensure_online(cli, False)
                    target_inp, auto_link = await _get_live_dialog_and_link(cli, cid)

                    inv_link = (gb_link_in.value or "").strip()
                    if not inv_link or "http" not in inv_link:
                        inv_link = auto_link
                    if inv_link:
                        st["gbot_invite_link"] = inv_link
                        gb_link_in.value = inv_link

                    if not inv_link:
                        gb_stat.value, gb_stat.color = "❌ لینک دعوت گپ دریافت نشد! مطمئن شوید در گپ ادمین هستید.", RED_NEON
                        confirm_gb_btn.disabled = False
                        safe_up()
                        return

                    gbc = _SClient(GBOT_SESSION_PATH)
                    await asyncio.wait_for(gbc.connect(), timeout=12.0)
                    if not await gbc.is_user_authorized():
                        gb_stat.value, gb_stat.color = "❌ نشست اکانت بات منقضی شده؛ دکمه «تغییر» بالا را بزنید.", RED_NEON
                        confirm_gb_btn.disabled = False
                        safe_up()
                        return

                    bot_me = await asyncio.wait_for(gbc.get_me(), timeout=6.0)
                    bot_uid = str(getattr(bot_me, "id", "") or "").strip()
                    bot_uname = str(getattr(bot_me, "username", "") or "").strip().lstrip("@").lower()
                    bot_fname = str(getattr(bot_me, "first_name", "") or "").strip()

                    m_hash = re.search(r"(?:joinchat/|joing/|j/|g/|[+])([A-Za-z0-9_=-]{4,})", inv_link)
                    pure_hash = m_hash.group(1) if m_hash else inv_link.rstrip("/").split("/")[-1].lstrip("+")
                    candidates = list(dict.fromkeys([
                        pure_hash,
                        f"+{pure_hash}",
                        inv_link,
                        f"https://splus.ir/joing/{pure_hash}",
                        f"https://splus.ir/joinchat/{pure_hash}",
                    ]))

                    joined = False
                    last_err = ""
                    for cand in candidates:
                        try:
                            chk = await asyncio.wait_for(gbc(CheckChatInviteRequest(hash=cand)), timeout=5.0)
                            if "already" in type(chk).__name__.lower():
                                joined = True
                                break
                        except Exception:
                            pass

                        try:
                            await asyncio.wait_for(gbc(ImportChatInviteRequest(hash=cand)), timeout=8.0)
                            joined = True
                            break
                        except Exception as ex_j:
                            es = str(ex_j)
                            if any(k in es.lower() for k in ("already", "participant", "عضو")):
                                joined = True
                                break
                            last_err = es

                    await asyncio.sleep(1.2)
                    in_dlgs = False
                    try:
                        async for d in gbc.iter_dialogs(limit=80):
                            if _norm_gid(getattr(d, "id", "")) == _norm_gid(cid):
                                in_dlgs = True
                                break
                    except Exception:
                        pass

                    if not (joined or in_dlgs):
                        gb_stat.value, gb_stat.color = f"❌ عضویت بات انجام نشد ({last_err or 'لینک نامعتبر'}).", RED_NEON
                        confirm_gb_btn.disabled = False
                        safe_up()
                        return

                    gb_stat.value, gb_stat.color = "⏳ بات وارد گپ شد؛ در حال ادمین کردن خودکار با تگ bot...", "#F59E0B"
                    safe_up()

                    bot_ent_in_group = None
                    try:
                        async for u in cli.iter_participants(target_inp):
                            uid_s = str(getattr(u, "id", "") or "")
                            un_s = str(getattr(u, "username", "") or "").strip().lstrip("@").lower()
                            fn_s = str(getattr(u, "first_name", "") or "").strip()
                            if (bot_uid and uid_s == bot_uid) or (bot_uname and un_s == bot_uname) or (bot_fname and fn_s == bot_fname):
                                bot_ent_in_group = u
                                break
                    except Exception:
                        pass

                    if bot_ent_in_group is None:
                        bot_ent_in_group = int(bot_uid) if bot_uid.isdigit() else bot_uid

                    promoted_ok = False
                    promo_err = ""
                    try:
                        await asyncio.wait_for(
                            cli.edit_admin(
                                target_inp,
                                bot_ent_in_group,
                                change_info=True,
                                post_messages=True,
                                edit_messages=True,
                                delete_messages=True,
                                ban_users=True,
                                invite_users=True,
                                pin_messages=True,
                                add_admins=True,
                                manage_call=True,
                                anonymous=False,
                                is_admin=True,
                                title="bot",
                            ),
                            timeout=8.0,
                        )
                        promoted_ok = True
                    except Exception as e1:
                        try:
                            rights = ChatAdminRights(
                                change_info=True,
                                post_messages=True,
                                edit_messages=True,
                                delete_messages=True,
                                ban_users=True,
                                invite_users=True,
                                pin_messages=True,
                                add_admins=True,
                                manage_call=True,
                                anonymous=False,
                                other=True,
                            )
                            await asyncio.wait_for(
                                cli(EditAdminRequest(channel=target_inp, user_id=bot_ent_in_group, admin_rights=rights, rank="bot")),
                                timeout=8.0,
                            )
                            promoted_ok = True
                        except Exception as e2:
                            promo_err = str(e2 or e1)

                    lic_k = str(load_json(LIC_FILE, {}).get("key", "")).strip()
                    exp_str = "مطابق اعتبار لایسنس"
                    try:
                        async with httpx.AsyncClient(timeout=10.0) as http:
                            resp = await http.post(
                                f"{LICENSE_URL.rstrip('/')}/api/group-bot/activate",
                                json={
                                    "key": lic_k,
                                    "hwid": did,
                                    "group_id": cid,
                                    "group_title": title,
                                    "invite_link": inv_link,
                                    "bot_id": f"@{bot_uname}" if bot_uname else bot_uid,
                                },
                            )
                            data = resp.json()
                            if data.get("expires_at"):
                                exp_str = str(data["expires_at"])[:16].replace("T", " ")
                    except Exception:
                        pass

                    ag = [x for x in grp_bot_cfg.get("active_groups", []) if x.get("id") != cid]
                    ag.append({"id": cid, "title": title, "expires_str": exp_str})
                    grp_bot_cfg["active_groups"] = ag
                    save_json(GRP_BOT_FILE, grp_bot_cfg)
                    draw_active_gb()

                    if promoted_ok:
                        done_msg = f"✅ بات مدیریت گپ در «{title}» عضو شد و به‌طور خودکار با تگ bot و تمام دسترسی‌ها ادمین شد! لذت ببرید 🎉"
                    else:
                        done_msg = f"✅ بات در «{title}» عضو شد ({promo_err})؛ بات رو ادمین کنید و لذت ببرید 🎉"
                    gb_stat.value, gb_stat.color = done_msg, "#10B981"
                    log(f"🛡️ {done_msg}", "#10B981")
                except Exception as ex:
                    gb_stat.value, gb_stat.color = f"❌ خطا: {ex}", RED_NEON
                finally:
                    if gbc is not None:
                        try:
                            await gbc.disconnect()
                        except Exception:
                            pass
                    confirm_gb_btn.disabled = False
                    safe_up()

            async def _rel_gb(e):
                gb_stat.value, gb_stat.color = "⏳ در حال دریافت گپ‌ها...", "#F59E0B"
                safe_up()
                await fetch_dialogs(120)
                draw_gb_groups()
                gb_stat.value, gb_stat.color = "✅ لیست گپ‌ها به‌روز شد.", "#10B981"
                safe_up()

            confirm_gb_btn, _ = make_btn("✅ تایید، عضویت خودکار و ادمین کردن بات", _activate_group_bot, bgcolor=RED_PRIMARY, height=44)
            rel_gb_btn, _ = make_btn("🔄 بروزرسانی گپ‌ها", _rel_gb, bgcolor=RED_DARK, height=34)

            draw_gb_groups()
            draw_active_gb()
            st["on_dlg_cb"] = lambda: (draw_gb_groups(), safe_up())

            return ft.Column(spacing=8, controls=[
                gb_setup_box,
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text("🛡️ بات مدیریت گپ (عضویت خودکار + ادمین)", size=14, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                            rel_gb_btn,
                        ]),
                        gb_locked_badge,
                        gb_link_in,
                        sel_gb_lbl,
                        gb_col,
                        confirm_gb_btn,
                        gb_stat,
                    ]),
                ),
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON),
                    content=ft.Column(spacing=6, controls=[
                        ft.Text("📋 گپ‌های دارای بات فعال (خروج خودکار با پایان لایسنس)", size=13, weight=ft.FontWeight.BOLD, color="#10B981"),
                        act_col,
                    ]),
                ),
            ])

        # ==========================================
        def build_group_bot():
            gb_col = ft.Column(spacing=5, height=140, scroll=ft.ScrollMode.AUTO)
            if not grp_bot_cfg.get("bot_id"):
                grp_bot_cfg["bot_id"] = "@V3X_BOT"
                save_json(GRP_BOT_FILE, grp_bot_cfg)

            bot_id_in = ft.TextField(
                label="آیدی یا شناسه اکانت بات مدیریت گپ",
                value=grp_bot_cfg.get("bot_id", "@V3X_BOT"),
                hint_text="@V3X_BOT",
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
                on_change=lambda e: (grp_bot_cfg.update({"bot_id": (e.control.value or "").strip()}), save_json(GRP_BOT_FILE, grp_bot_cfg)),
            )
            gb_link_in = ft.TextField(
                label="لینک دعوت گپ (خودکار کپی می‌شود یا دستی وارد کنید)",
                value=st.get("gbot_invite_link", ""),
                hint_text="https://splus.ir/joinchat/...",
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
                on_change=lambda e: st.update({"gbot_invite_link": (e.control.value or "").strip()}),
            )
            sel_gb_lbl = ft.Text(
                f"🛡️ گپ انتخاب‌شده: {st['gbot_target_title']} ({st['gbot_target_id']})" if st["gbot_target_id"] else "⚠️ گپ مورد نظر را از لیست زیر انتخاب کنید",
                size=12, color="#10B981" if st["gbot_target_id"] else "#F59E0B", weight=ft.FontWeight.W_600,
            )
            gb_stat = ft.Text(st["gbot_status"], size=12, color="#10B981")
            act_col = ft.Column(spacing=5)

            async def _fetch_any_invite_link(cli, raw_cid: str, peers: list) -> str:
                info = st["dialog_entities"].get(raw_cid, {})
                for obj in [info.get("entity"), info.get("input")] + list(peers):
                    if obj is None or isinstance(obj, (int, str)):
                        continue
                    for attr in ("invite_link", "link", "join_link"):
                        val = getattr(obj, attr, None)
                        if isinstance(val, str) and "http" in val:
                            return val.strip()
                    uname = getattr(obj, "username", None)
                    if isinstance(uname, str) and uname.strip():
                        return f"https://splus.ir/{uname.strip().lstrip('@')}"

                helper_fn = globals().get("get_export_invite_link") or locals().get("get_export_invite_link")
                if callable(helper_fn):
                    try:
                        res = await helper_fn(cli, peers)
                        if res and "http" in str(res):
                            return str(res).strip()
                    except Exception:
                        pass

                mnames = [
                    "export_chat_invite_link", "get_chat_invite_link",
                    "create_chat_invite_link", "get_invite_link", "export_invite"
                ]
                for mn in dir(cli):
                    if not mn.startswith("_") and ("invite" in mn.lower() or "link" in mn.lower()) and mn not in mnames:
                        mnames.append(mn)

                for p in peers[:3]:
                    for mn in mnames:
                        fn = getattr(cli, mn, None)
                        if callable(fn):
                            try:
                                r = fn(p)
                                if inspect.isawaitable(r):
                                    r = await asyncio.wait_for(r, timeout=5.0)
                                if isinstance(r, str) and "http" in r:
                                    return r.strip()
                                for attr in ("link", "invite_link", "url"):
                                    v = getattr(r, attr, None) if not isinstance(r, dict) else r.get(attr)
                                    if isinstance(v, str) and "http" in v:
                                        return v.strip()
                            except Exception:
                                continue

                for mp in ("splusthon.tl.functions.messages", "splusthon.functions.messages"):
                    try:
                        req = getattr(importlib.import_module(mp), "ExportChatInviteRequest", None)
                        if req:
                            for p in peers[:2]:
                                try:
                                    r = await asyncio.wait_for(cli(req(p)), timeout=5.0)
                                    for attr in ("link", "invite_link"):
                                        v = getattr(r, attr, None)
                                        if isinstance(v, str) and "http" in v:
                                            return v.strip()
                                except Exception:
                                    pass
                    except Exception:
                        pass
                return ""

            def draw_gb_groups():
                gb_col.controls.clear()
                groups = [x for x in st["dialogs"] if x["kind"] == "group"]
                if not groups:
                    msg = "⏳ در حال دریافت گپ‌ها..." if st["dialogs_loading"] else "گپی یافت نشد."
                    gb_col.controls.append(ft.Text(msg, size=12, color=TEXT_MUTED))
                    return
                for it in groups[:35]:
                    cid, title = it["id"], it["title"]
                    sel = st["gbot_target_id"] == cid
                    gb_col.controls.append(ft.Container(
                        padding=ft.Padding.symmetric(horizontal=8, vertical=7),
                        border_radius=ft.BorderRadius.all(8),
                        ink=True,
                        bgcolor="#0C1F1A" if sel else BG_INPUT,
                        border=ft.Border.all(1.5 if sel else 1, "#10B981" if sel else BORDER_CRIMSON),
                        on_click=bind_async(_pick_gb_grp, cid, title),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text(f"👥 {title}", size=13, weight=ft.FontWeight.W_600, color=TEXT_WHITE, expand=True, max_lines=1),
                            ft.Text("✅ انتخاب‌شده" if sel else "انتخاب", size=11, color="#10B981" if sel else "#64748B"),
                        ]),
                    ))

            async def _pick_gb_grp(e, cid: str, title: str):
                st.update({"gbot_target_id": cid, "gbot_target_title": title})
                sel_gb_lbl.value, sel_gb_lbl.color = f"🛡️ گپ انتخاب‌شده: {title} ({cid})", "#10B981"
                draw_gb_groups()
                safe_up()
                try:
                    cli = get_client()
                    await ensure_online(cli, False)
                    peers = await get_peer_candidates(cli, cid)
                    lk = await _fetch_any_invite_link(cli, cid, peers)
                    if lk:
                        st["gbot_invite_link"] = lk
                        gb_link_in.value = lk
                        try:
                            page.set_clipboard(lk)
                        except Exception:
                            pass
                        gb_stat.value, gb_stat.color = f"🔗 لینک گپ کپی شد: {lk}", "#10B981"
                        safe_up()
                except Exception:
                    pass

            def draw_active_gb():
                act_col.controls.clear()
                ag = grp_bot_cfg.get("active_groups", [])
                if not ag:
                    act_col.controls.append(ft.Text("هنوز گپی به بات مدیریت متصل نشده است.", size=12, color=TEXT_MUTED))
                    return
                for idx, item in enumerate(ag):
                    rem_b, _ = make_btn("لغو", bind_async(_remove_gb_grp, idx), color=RED_NEON, kind="text")
                    act_col.controls.append(ft.Container(
                        padding=ft.Padding.all(8),
                        border_radius=ft.BorderRadius.all(8),
                        bgcolor=BG_INPUT,
                        border=ft.Border.all(1, "#10B981"),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Column(spacing=1, expand=True, controls=[
                                ft.Text(f"🛡️ {item.get('title', '')}", size=12, weight=ft.FontWeight.BOLD, color=TEXT_WHITE),
                                ft.Text(f"انقضا و خروج خودکار بات: {item.get('expires_str', 'مطابق لایسنس')}", size=11, color="#10B981"),
                            ]),
                            rem_b,
                        ]),
                    ))

            async def _remove_gb_grp(e, idx: int):
                ag = grp_bot_cfg.get("active_groups", [])
                if 0 <= idx < len(ag):
                    removed = ag.pop(idx)
                    save_json(GRP_BOT_FILE, grp_bot_cfg)
                    draw_active_gb()
                    safe_up()
                    try:
                        lic_k = str(load_json(LIC_FILE, {}).get("key", "")).strip()
                        async with httpx.AsyncClient(timeout=10.0) as http:
                            await http.post(f"{LICENSE_URL.rstrip('/')}/api/group-bot/deactivate", json={"key": lic_k, "hwid": did, "group_id": removed.get("id")})
                    except Exception:
                        pass

            async def _activate_group_bot(e):
                cid = st["gbot_target_id"]
                title = st["gbot_target_title"] or cid
                if not cid:
                    gb_stat.value, gb_stat.color = "❌ ابتدا یک گپ انتخاب کنید!", RED_NEON; safe_up(); return

                confirm_gb_btn.disabled = True
                gb_stat.value, gb_stat.color = "⏳ در حال عضویت بات مدیریت در گپ...", "#F59E0B"
                safe_up()
                try:
                    cli = get_client()
                    await ensure_online(cli, False)
                    peers = await get_peer_candidates(cli, cid)
                    inv_link = (gb_link_in.value or "").strip()
                    if not inv_link or "http" not in inv_link:
                        inv_link = await _fetch_any_invite_link(cli, cid, peers)
                    if inv_link:
                        st["gbot_invite_link"] = inv_link
                        gb_link_in.value = inv_link
                        try:
                            page.set_clipboard(inv_link)
                        except Exception:
                            pass

                    bot_uid = (bot_id_in.value or "@V3X_BOT").strip()
                    if bot_uid:
                        try:
                            b_ent = await resolve_peer(cli, bot_uid)
                            itc = getattr(cli, "invite_to_channel", None)
                            acu = getattr(cli, "add_chat_user", None)
                            if callable(itc):
                                r = itc(peers[0], [b_ent])
                                if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=6.0)
                            elif callable(acu):
                                r = acu(peers[0], b_ent, 10)
                                if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=6.0)
                        except Exception:
                            pass

                    if not inv_link:
                        gb_stat.value, gb_stat.color = "⚠️ لینک گپ خودکار دریافت نشد (احتمالاً ادمین نیستید)؛ لینک گپ را در کادر بالا پیست کنید و دوباره تایید بزنید.", "#F59E0B"
                        confirm_gb_btn.disabled = False
                        safe_up()
                        return

                    lic_k = str(load_json(LIC_FILE, {}).get("key", "")).strip()
                    exp_str = "مطابق اعتبار لایسنس"
                    async with httpx.AsyncClient(timeout=12.0) as http:
                        resp = await http.post(
                            f"{LICENSE_URL.rstrip('/')}/api/group-bot/activate",
                            json={
                                "key": lic_k,
                                "hwid": did,
                                "group_id": cid,
                                "group_title": title,
                                "invite_link": inv_link,
                                "bot_id": bot_uid,
                            },
                        )
                        data = resp.json()
                        if not data.get("ok"):
                            gb_stat.value, gb_stat.color = f"❌ {data.get('error', 'خطا در ثبت گپ')}", RED_NEON
                            confirm_gb_btn.disabled = False
                            safe_up()
                            return
                        if data.get("expires_at"):
                            exp_str = str(data["expires_at"])[:16].replace("T", " ")

                    ag = [x for x in grp_bot_cfg.get("active_groups", []) if x.get("id") != cid]
                    ag.append({"id": cid, "title": title, "expires_str": exp_str})
                    grp_bot_cfg["active_groups"] = ag
                    save_json(GRP_BOT_FILE, grp_bot_cfg)
                    draw_active_gb()
                    done_msg = f"✅ بات مدیریت گپ در «{title}» عضو شد! بات رو ادمین کنید و لذت ببرید 🎉"
                    gb_stat.value, gb_stat.color = done_msg, "#10B981"
                    log(f"🛡️ {done_msg}", "#10B981")
                except Exception as ex:
                    gb_stat.value, gb_stat.color = f"❌ خطا: {ex}", RED_NEON
                finally:
                    confirm_gb_btn.disabled = False
                    safe_up()

            async def _rel_gb(e):
                gb_stat.value, gb_stat.color = "⏳ در حال دریافت گپ‌ها...", "#F59E0B"; safe_up()
                await fetch_dialogs(120)
                draw_gb_groups()
                gb_stat.value, gb_stat.color = "✅ لیست گپ‌ها به‌روز شد.", "#10B981"
                safe_up()

            confirm_gb_btn, _ = make_btn("✅ تایید و عضویت بات در گپ", _activate_group_bot, bgcolor=RED_PRIMARY, height=44)
            rel_gb_btn, _ = make_btn("🔄 بروزرسانی گپ‌ها", _rel_gb, bgcolor=RED_DARK, height=34)

            draw_gb_groups()
            draw_active_gb()
            st["on_dlg_cb"] = lambda: (draw_gb_groups(), safe_up())

            return ft.Column(spacing=8, controls=[
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text("🛡️ بات مدیریت گپ (عضویت خودکار)", size=14, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                            rel_gb_btn,
                        ]),
                        bot_id_in,
                        gb_link_in,
                        sel_gb_lbl,
                        gb_col,
                        confirm_gb_btn,
                        gb_stat,
                    ]),
                ),
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON),
                    content=ft.Column(spacing=6, controls=[
                        ft.Text("📋 گپ‌های دارای بات فعال (خروج خودکار با پایان لایسنس)", size=13, weight=ft.FontWeight.BOLD, color="#10B981"),
                        act_col,
                    ]),
                ),
            ])
        # ==========================================
        def build_group_bot():
            gb_col = ft.Column(spacing=5, height=140, scroll=ft.ScrollMode.AUTO)
            if not grp_bot_cfg.get("bot_id"):
                grp_bot_cfg["bot_id"] = "@V3X_BOT"
                save_json(GRP_BOT_FILE, grp_bot_cfg)

            bot_id_in = ft.TextField(
                label="آیدی یا شناسه اکانت بات مدیریت گپ",
                value=grp_bot_cfg.get("bot_id", "@V3X_BOT"),
                hint_text="@V3X_BOT",
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
                on_change=lambda e: (grp_bot_cfg.update({"bot_id": (e.control.value or "").strip()}), save_json(GRP_BOT_FILE, grp_bot_cfg)),
            )
            gb_link_in = ft.TextField(
                label="لینک دعوت گپ (خودکار کپی می‌شود یا دستی وارد کنید)",
                value=st.get("gbot_invite_link", ""),
                hint_text="https://splus.ir/joinchat/...",
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
                on_change=lambda e: st.update({"gbot_invite_link": (e.control.value or "").strip()}),
            )
            sel_gb_lbl = ft.Text(
                f"🛡️ گپ انتخاب‌شده: {st['gbot_target_title']} ({st['gbot_target_id']})" if st["gbot_target_id"] else "⚠️ گپ مورد نظر را از لیست زیر انتخاب کنید",
                size=12, color="#10B981" if st["gbot_target_id"] else "#F59E0B", weight=ft.FontWeight.W_600,
            )
            gb_stat = ft.Text(st["gbot_status"], size=12, color="#10B981")
            act_col = ft.Column(spacing=5)

            async def _fetch_any_invite_link(cli, raw_cid: str, peers: list) -> str:
                info = st["dialog_entities"].get(raw_cid, {})
                for obj in [info.get("entity"), info.get("input")] + list(peers):
                    if obj is None or isinstance(obj, (int, str)):
                        continue
                    for attr in ("invite_link", "link", "join_link"):
                        val = getattr(obj, attr, None)
                        if isinstance(val, str) and "http" in val:
                            return val.strip()
                    uname = getattr(obj, "username", None)
                    if isinstance(uname, str) and uname.strip():
                        return f"https://splus.ir/{uname.strip().lstrip('@')}"

                helper_fn = globals().get("get_export_invite_link") or locals().get("get_export_invite_link")
                if callable(helper_fn):
                    try:
                        res = await helper_fn(cli, peers)
                        if res and "http" in str(res):
                            return str(res).strip()
                    except Exception:
                        pass

                mnames = [
                    "export_chat_invite_link", "get_chat_invite_link",
                    "create_chat_invite_link", "get_invite_link", "export_invite"
                ]
                for mn in dir(cli):
                    if not mn.startswith("_") and ("invite" in mn.lower() or "link" in mn.lower()) and mn not in mnames:
                        mnames.append(mn)

                for p in peers[:3]:
                    for mn in mnames:
                        fn = getattr(cli, mn, None)
                        if callable(fn):
                            try:
                                r = fn(p)
                                if inspect.isawaitable(r):
                                    r = await asyncio.wait_for(r, timeout=5.0)
                                if isinstance(r, str) and "http" in r:
                                    return r.strip()
                                for attr in ("link", "invite_link", "url"):
                                    v = getattr(r, attr, None) if not isinstance(r, dict) else r.get(attr)
                                    if isinstance(v, str) and "http" in v:
                                        return v.strip()
                            except Exception:
                                continue

                for mp in ("splusthon.tl.functions.messages", "splusthon.functions.messages"):
                    try:
                        req = getattr(importlib.import_module(mp), "ExportChatInviteRequest", None)
                        if req:
                            for p in peers[:2]:
                                try:
                                    r = await asyncio.wait_for(cli(req(p)), timeout=5.0)
                                    for attr in ("link", "invite_link"):
                                        v = getattr(r, attr, None)
                                        if isinstance(v, str) and "http" in v:
                                            return v.strip()
                                except Exception:
                                    pass
                    except Exception:
                        pass
                return ""

            def draw_gb_groups():
                gb_col.controls.clear()
                groups = [x for x in st["dialogs"] if x["kind"] == "group"]
                if not groups:
                    msg = "⏳ در حال دریافت گپ‌ها..." if st["dialogs_loading"] else "گپی یافت نشد."
                    gb_col.controls.append(ft.Text(msg, size=12, color=TEXT_MUTED))
                    return
                for it in groups[:35]:
                    cid, title = it["id"], it["title"]
                    sel = st["gbot_target_id"] == cid
                    gb_col.controls.append(ft.Container(
                        padding=ft.Padding.symmetric(horizontal=8, vertical=7),
                        border_radius=ft.BorderRadius.all(8),
                        ink=True,
                        bgcolor="#0C1F1A" if sel else BG_INPUT,
                        border=ft.Border.all(1.5 if sel else 1, "#10B981" if sel else BORDER_CRIMSON),
                        on_click=bind_async(_pick_gb_grp, cid, title),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text(f"👥 {title}", size=13, weight=ft.FontWeight.W_600, color=TEXT_WHITE, expand=True, max_lines=1),
                            ft.Text("✅ انتخاب‌شده" if sel else "انتخاب", size=11, color="#10B981" if sel else "#64748B"),
                        ]),
                    ))

            async def _pick_gb_grp(e, cid: str, title: str):
                st.update({"gbot_target_id": cid, "gbot_target_title": title})
                sel_gb_lbl.value, sel_gb_lbl.color = f"🛡️ گپ انتخاب‌شده: {title} ({cid})", "#10B981"
                draw_gb_groups()
                safe_up()
                try:
                    cli = get_client()
                    await ensure_online(cli, False)
                    peers = await get_peer_candidates(cli, cid)
                    lk = await _fetch_any_invite_link(cli, cid, peers)
                    if lk:
                        st["gbot_invite_link"] = lk
                        gb_link_in.value = lk
                        try:
                            page.set_clipboard(lk)
                        except Exception:
                            pass
                        gb_stat.value, gb_stat.color = f"🔗 لینک گپ کپی شد: {lk}", "#10B981"
                        safe_up()
                except Exception:
                    pass

            def draw_active_gb():
                act_col.controls.clear()
                ag = grp_bot_cfg.get("active_groups", [])
                if not ag:
                    act_col.controls.append(ft.Text("هنوز گپی به بات مدیریت متصل نشده است.", size=12, color=TEXT_MUTED))
                    return
                for idx, item in enumerate(ag):
                    rem_b, _ = make_btn("لغو", bind_async(_remove_gb_grp, idx), color=RED_NEON, kind="text")
                    act_col.controls.append(ft.Container(
                        padding=ft.Padding.all(8),
                        border_radius=ft.BorderRadius.all(8),
                        bgcolor=BG_INPUT,
                        border=ft.Border.all(1, "#10B981"),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Column(spacing=1, expand=True, controls=[
                                ft.Text(f"🛡️ {item.get('title', '')}", size=12, weight=ft.FontWeight.BOLD, color=TEXT_WHITE),
                                ft.Text(f"انقضا و خروج خودکار بات: {item.get('expires_str', 'مطابق لایسنس')}", size=11, color="#10B981"),
                            ]),
                            rem_b,
                        ]),
                    ))

            async def _remove_gb_grp(e, idx: int):
                ag = grp_bot_cfg.get("active_groups", [])
                if 0 <= idx < len(ag):
                    removed = ag.pop(idx)
                    save_json(GRP_BOT_FILE, grp_bot_cfg)
                    draw_active_gb()
                    safe_up()
                    try:
                        lic_k = str(load_json(LIC_FILE, {}).get("key", "")).strip()
                        async with httpx.AsyncClient(timeout=10.0) as http:
                            await http.post(f"{LICENSE_URL.rstrip('/')}/api/group-bot/deactivate", json={"key": lic_k, "hwid": did, "group_id": removed.get("id")})
                    except Exception:
                        pass

            async def _activate_group_bot(e):
                cid = st["gbot_target_id"]
                title = st["gbot_target_title"] or cid
                if not cid:
                    gb_stat.value, gb_stat.color = "❌ ابتدا یک گپ انتخاب کنید!", RED_NEON; safe_up(); return

                confirm_gb_btn.disabled = True
                gb_stat.value, gb_stat.color = "⏳ در حال کپی لینک گپ و ارسال به بات...", "#F59E0B"
                safe_up()
                try:
                    cli = get_client()
                    await ensure_online(cli, False)
                    peers = await get_peer_candidates(cli, cid)
                    inv_link = (gb_link_in.value or "").strip()
                    if not inv_link or "http" not in inv_link:
                        inv_link = await _fetch_any_invite_link(cli, cid, peers)
                    if inv_link:
                        st["gbot_invite_link"] = inv_link
                        gb_link_in.value = inv_link
                        try:
                            page.set_clipboard(inv_link)
                        except Exception:
                            pass

                    bot_uid = (bot_id_in.value or "@V3X_BOT").strip()
                    if bot_uid:
                        try:
                            b_ent = await resolve_peer(cli, bot_uid)
                            itc = getattr(cli, "invite_to_channel", None)
                            acu = getattr(cli, "add_chat_user", None)
                            if callable(itc):
                                r = itc(peers[0], [b_ent])
                                if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=6.0)
                            elif callable(acu):
                                r = acu(peers[0], b_ent, 10)
                                if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=6.0)
                        except Exception:
                            pass

                    if not inv_link:
                        gb_stat.value, gb_stat.color = "⚠️ لینک گپ خودکار دریافت نشد (احتمالاً ادمین نیستید)؛ لینک گپ را در کادر بالا پیست کنید و دوباره تایید بزنید.", "#F59E0B"
                        confirm_gb_btn.disabled = False
                        safe_up()
                        return

                    lic_k = str(load_json(LIC_FILE, {}).get("key", "")).strip()
                    exp_str = "مطابق اعتبار لایسنس"
                    async with httpx.AsyncClient(timeout=12.0) as http:
                        resp = await http.post(
                            f"{LICENSE_URL.rstrip('/')}/api/group-bot/activate",
                            json={
                                "key": lic_k,
                                "hwid": did,
                                "group_id": cid,
                                "group_title": title,
                                "invite_link": inv_link,
                                "bot_id": bot_uid,
                            },
                        )
                        data = resp.json()
                        if not data.get("ok"):
                            gb_stat.value, gb_stat.color = f"❌ {data.get('error', 'خطا در ثبت گپ')}", RED_NEON
                            confirm_gb_btn.disabled = False
                            safe_up()
                            return
                        if data.get("expires_at"):
                            exp_str = str(data["expires_at"])[:16].replace("T", " ")

                    ag = [x for x in grp_bot_cfg.get("active_groups", []) if x.get("id") != cid]
                    ag.append({"id": cid, "title": title, "expires_str": exp_str})
                    grp_bot_cfg["active_groups"] = ag
                    save_json(GRP_BOT_FILE, grp_bot_cfg)
                    draw_active_gb()
                    gb_stat.value, gb_stat.color = f"✅ لینک کپی و به بات ارسال شد! بات ظرف ۱۵ ثانیه در «{title}» عضو می‌شود.", "#10B981"
                    log(f"🛡️ بات مدیریت گپ برای «{title}» فعال شد ✅", "#10B981")
                except Exception as ex:
                    gb_stat.value, gb_stat.color = f"❌ خطا: {ex}", RED_NEON
                finally:
                    confirm_gb_btn.disabled = False
                    safe_up()

            async def _rel_gb(e):
                gb_stat.value, gb_stat.color = "⏳ در حال دریافت گپ‌ها...", "#F59E0B"; safe_up()
                await fetch_dialogs(120)
                draw_gb_groups()
                gb_stat.value, gb_stat.color = "✅ لیست گپ‌ها به‌روز شد.", "#10B981"
                safe_up()

            confirm_gb_btn, _ = make_btn("✅ تایید و عضویت بات در گپ", _activate_group_bot, bgcolor=RED_PRIMARY, height=44)
            rel_gb_btn, _ = make_btn("🔄 بروزرسانی گپ‌ها", _rel_gb, bgcolor=RED_DARK, height=34)

            draw_gb_groups()
            draw_active_gb()
            st["on_dlg_cb"] = lambda: (draw_gb_groups(), safe_up())

            return ft.Column(spacing=8, controls=[
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text("🛡️ بات مدیریت گپ (عضویت خودکار)", size=14, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                            rel_gb_btn,
                        ]),
                        bot_id_in,
                        gb_link_in,
                        sel_gb_lbl,
                        gb_col,
                        confirm_gb_btn,
                        gb_stat,
                    ]),
                ),
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON),
                    content=ft.Column(spacing=6, controls=[
                        ft.Text("📋 گپ‌های دارای بات فعال (خروج خودکار با پایان لایسنس)", size=13, weight=ft.FontWeight.BOLD, color="#10B981"),
                        act_col,
                    ]),
                ),
            ])
        # ==========================================
        def build_group_bot():
            gb_col = ft.Column(spacing=5, height=145, scroll=ft.ScrollMode.AUTO)
            bot_id_in = ft.TextField(
                label="آیدی یا شناسه اکانت بات مدیریت گپ",
                value=grp_bot_cfg.get("bot_id", ""),
                hint_text="@MyGroupBot یا شناسه عددی بات",
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
                on_change=lambda e: (grp_bot_cfg.update({"bot_id": (e.control.value or "").strip()}), save_json(GRP_BOT_FILE, grp_bot_cfg)),
            )
            sel_gb_lbl = ft.Text(
                f"🛡️ گپ انتخاب‌شده: {st['gbot_target_title']} ({st['gbot_target_id']})" if st["gbot_target_id"] else "⚠️ گپ مورد نظر را از لیست زیر انتخاب کنید",
                size=12, color="#10B981" if st["gbot_target_id"] else "#F59E0B", weight=ft.FontWeight.W_600,
            )
            gb_stat = ft.Text(st["gbot_status"], size=12, color="#10B981")
            act_col = ft.Column(spacing=5)

            def draw_gb_groups():
                gb_col.controls.clear()
                groups = [x for x in st["dialogs"] if x["kind"] == "group"]
                if not groups:
                    msg = "⏳ در حال دریافت گپ‌ها..." if st["dialogs_loading"] else "گپی یافت نشد."
                    gb_col.controls.append(ft.Text(msg, size=12, color=TEXT_MUTED))
                    return
                for it in groups[:35]:
                    cid, title = it["id"], it["title"]
                    sel = st["gbot_target_id"] == cid
                    gb_col.controls.append(ft.Container(
                        padding=ft.Padding.symmetric(horizontal=8, vertical=7),
                        border_radius=ft.BorderRadius.all(8),
                        ink=True,
                        bgcolor="#0C1F1A" if sel else BG_INPUT,
                        border=ft.Border.all(1.5 if sel else 1, "#10B981" if sel else BORDER_CRIMSON),
                        on_click=bind_async(_pick_gb_grp, cid, title),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text(f"👥 {title}", size=13, weight=ft.FontWeight.W_600, color=TEXT_WHITE, expand=True, max_lines=1),
                            ft.Text("✅ انتخاب‌شده" if sel else "انتخاب", size=11, color="#10B981" if sel else "#64748B"),
                        ]),
                    ))

            async def _pick_gb_grp(e, cid: str, title: str):
                st.update({"gbot_target_id": cid, "gbot_target_title": title})
                sel_gb_lbl.value, sel_gb_lbl.color = f"🛡️ گپ انتخاب‌شده: {title} ({cid})", "#10B981"
                draw_gb_groups()
                safe_up()

            def draw_active_gb():
                act_col.controls.clear()
                ag = grp_bot_cfg.get("active_groups", [])
                if not ag:
                    act_col.controls.append(ft.Text("هنوز گپی به بات مدیریت متصل نشده است.", size=12, color=TEXT_MUTED))
                    return
                for idx, item in enumerate(ag):
                    rem_b, _ = make_btn("لغو", bind_async(_remove_gb_grp, idx), color=RED_NEON, kind="text")
                    act_col.controls.append(ft.Container(
                        padding=ft.Padding.all(8),
                        border_radius=ft.BorderRadius.all(8),
                        bgcolor=BG_INPUT,
                        border=ft.Border.all(1, "#10B981"),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Column(spacing=1, expand=True, controls=[
                                ft.Text(f"🛡️ {item.get('title', '')}", size=12, weight=ft.FontWeight.BOLD, color=TEXT_WHITE),
                                ft.Text(f"انقضا و خروج خودکار بات: {item.get('expires_str', 'مطابق لایسنس')}", size=11, color="#10B981"),
                            ]),
                            rem_b,
                        ]),
                    ))

            async def _remove_gb_grp(e, idx: int):
                ag = grp_bot_cfg.get("active_groups", [])
                if 0 <= idx < len(ag):
                    removed = ag.pop(idx)
                    save_json(GRP_BOT_FILE, grp_bot_cfg)
                    draw_active_gb()
                    safe_up()
                    try:
                        lic_k = str(load_json(LIC_FILE, {}).get("key", "")).strip()
                        async with httpx.AsyncClient(timeout=10.0) as http:
                            await http.post(f"{LICENSE_URL.rstrip('/')}/api/group-bot/deactivate", json={"key": lic_k, "hwid": did, "group_id": removed.get("id")})
                    except Exception:
                        pass

            async def _activate_group_bot(e):
                cid = st["gbot_target_id"]
                title = st["gbot_target_title"] or cid
                if not cid:
                    gb_stat.value, gb_stat.color = "❌ ابتدا یک گپ انتخاب کنید!", RED_NEON; safe_up(); return

                confirm_gb_btn.disabled = True
                gb_stat.value, gb_stat.color = "⏳ در حال ارسال دستور عضویت بات مدیریت گپ...", "#F59E0B"
                safe_up()
                try:
                    await ensure_online(c, False)
                    peers = await get_peer_candidates(c, cid)
                    inv_link = await get_export_invite_link(c, peers)

                    bot_uid = (bot_id_in.value or "").strip()
                    if bot_uid:
                        try:
                            b_ent = await resolve_peer(c, bot_uid)
                            itc = getattr(c, "invite_to_channel", None)
                            acu = getattr(c, "add_chat_user", None)
                            if callable(itc):
                                r = itc(peers[0], [b_ent])
                                if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=6.0)
                            elif callable(acu):
                                r = acu(peers[0], b_ent, 10)
                                if inspect.isawaitable(r): await asyncio.wait_for(r, timeout=6.0)
                        except Exception:
                            pass

                    lic_k = str(load_json(LIC_FILE, {}).get("key", "")).strip()
                    exp_str = "مطابق اعتبار لایسنس"
                    async with httpx.AsyncClient(timeout=12.0) as http:
                        resp = await http.post(
                            f"{LICENSE_URL.rstrip('/')}/api/group-bot/activate",
                            json={
                                "key": lic_k,
                                "hwid": did,
                                "group_id": cid,
                                "group_title": title,
                                "invite_link": inv_link,
                                "bot_id": bot_uid,
                            },
                        )
                        data = resp.json()
                        if not data.get("ok"):
                            gb_stat.value, gb_stat.color = f"❌ {data.get('error', 'خطا در ثبت گپ')}", RED_NEON
                            confirm_gb_btn.disabled = False
                            safe_up()
                            return
                        if data.get("expires_at"):
                            exp_str = str(data["expires_at"])[:16].replace("T", " ")

                    ag = [x for x in grp_bot_cfg.get("active_groups", []) if x.get("id") != cid]
                    ag.append({"id": cid, "title": title, "expires_str": exp_str})
                    grp_bot_cfg["active_groups"] = ag
                    save_json(GRP_BOT_FILE, grp_bot_cfg)
                    draw_active_gb()
                    gb_stat.value, gb_stat.color = f"✅ تایید شد! بات مدیریت گپ در «{title}» عضو می‌شود و پس از پایان لایسنس لفت می‌دهد.", "#10B981"
                    log(f"🛡️ بات مدیریت گپ برای «{title}» فعال شد ✅", "#10B981")
                except Exception as ex:
                    gb_stat.value, gb_stat.color = f"❌ خطا: {ex}", RED_NEON
                finally:
                    confirm_gb_btn.disabled = False
                    safe_up()

            async def _rel_gb(e):
                gb_stat.value, gb_stat.color = "⏳ در حال دریافت گپ‌ها...", "#F59E0B"; safe_up()
                await fetch_dialogs(120)
                draw_gb_groups()
                gb_stat.value, gb_stat.color = "✅ لیست گپ‌ها بروزرسانی شد.", "#10B981"; safe_up()

            st["on_dlg_cb"] = lambda: (draw_gb_groups(), safe_up())
            rgb_b, _ = make_btn("🔄 بروزرسانی گپ‌ها", _rel_gb, height=36, expand=True)
            confirm_gb_btn, _ = make_btn("✅ تایید و عضویت بات در گپ", _activate_group_bot, height=44)
            draw_gb_groups()
            draw_active_gb()

            return ft.Column(spacing=8, controls=[
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text("🛡️ بات مدیریت گپ (عضویت خودکار)", size=15, weight=ft.FontWeight.BOLD, color=RED_NEON),
                            rgb_b,
                        ]),
                        bot_id_in,
                        sel_gb_lbl,
                        gb_col,
                        confirm_gb_btn,
                        gb_stat,
                    ]),
                ),
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON),
                    content=ft.Column(spacing=6, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Text("📋 گپ‌های دارای بات فعال (خروج خودکار با پایان لایسنس)", size=13, weight=ft.FontWeight.BOLD, color="#10B981"),
                        act_col,
                    ]),
                ),
            ])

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
                for it in groups[:35]:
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
                await fetch_dialogs(120)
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
        # تب اختصاصی آلترا ۲: فوروارد خودکار قفل‌شده (بدون دسترسی مشتری به اکانت)
        # ==========================================
        # تب اختصاصی آلترا ۲: فوروارد خودکار دائمی (متصل برای همیشه + انتخاب چنل/گپ/پی‌وی و پیام در هر گوشی)
        # ==========================================
        def build_auto_forward():
            import base64 as _b64
            from splusthon import SoroushClient as _SClient

            EMBEDDED_FWD_B64 = "U1FMaXRlIGZvcm1hdCAzABAAAQEAQCAgAAAAEAAAAAcAAAAAAAAAAAAAAAUAAAAEAAAAAAAAAAAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAC6Vyg0NUAAGCtoAD7IOfg1YC98NGwraAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAggIGBxclJQGDR3RhYmxldXBkYXRlX3N0YXRldXBkYXRlX3N0YXRlB0NSRUFURSBUQUJMRSB1cGRhdGVfc3RhdGUgKAogICAgICAgICAgICAgICAgICAgIGlkIGludGVnZXIgcHJpbWFyeSBrZXksCiAgICAgICAgICAgICAgICAgICAgcHRzIGludGVnZXIsCiAgICAgICAgICAgICAgICAgICAgcXRzIGludGVnZXIsCiAgICAgICAgICAgICAgICAgICAgZGF0ZSBpbnRlZ2VyLAogICAgICAgICAgICAgICAgICAgIHNlcSBpbnRlZ2VyCiAgICAgICAgICAgICAgICApgjkEBxchIQGEPXRhYmxlc2VudF9maWxlc3NlbnRfZmlsZXMFQ1JFQVRFIFRBQkxFIHNlbnRfZmlsZXMgKAogICAgICAgICAgICAgICAgICAgIG1kNV9kaWdlc3QgYmxvYiwKICAgICAgICAgICAgICAgICAgICBmaWxlX3NpemUgaW50ZWdlciwKICAgICAgICAgICAgICAgICAgICB0eXBlIGludGVnZXIsCiAgICAgICAgICAgICAgICAgICAgaWQgaW50ZWdlciwKICAgICAgICAgICAgICAgICAgICBoYXNoIGludGVnZXIsCiAgICAgICAgICAgICAgICAgICAgcHJpbWFyeSBrZXkobWQ1X2RpZ2VzdCwgZmlsZV9zaXplLCB0eXBlKQogICAgICAgICAgICAgICAgKTMFBhdHIQEAaW5kZXhzcWxpdGVfYXV0b2luZGV4X3NlbnRfZmlsZXNfMXNlbnRfZmlsZXMGAAAACAAAAACCIwMHFx0dAYQZdGFibGVlbnRpdGllc2VudGl0aWVzBENSRUFURSBUQUJMRSBlbnRpdGllcyAoCiAgICAgICAgICAgICAgICAgICAgaWQgaW50ZWdlciBwcmltYXJ5IGtleSwKICAgICAgICAgICAgICAgICAgICBoYXNoIGludGVnZXIgbm90IG51bGwsCiAgICAgICAgICAgICAgICAgICAgdXNlcm5hbWUgdGV4dCwKICAgICAgICAgICAgICAgICAgICBwaG9uZSBpbnRlZ2VyLAogICAgICAgICAgICAgICAgICAgIG5hbWUgdGV4dCwKICAgICAgICAgICAgICAgICAgICBkYXRlIGludGVnZXIKICAgICAgICAgICAgICAgICmCMQIHFx0dAYQ1dGFibGVzZXNzaW9uc3Nlc3Npb25zA0NSRUFURSBUQUJMRSBzZXNzaW9ucyAoCiAgICAgICAgICAgICAgICAgICAgZGNfaWQgaW50ZWdlciBwcmltYXJ5IGtleSwKICAgICAgICAgICAgICAgICAgICBzZXJ2ZXJfYWRkcmVzcyB0ZXh0LAogICAgICAgICAgICAgICAgICAgIHBvcnQgaW50ZWdlciwKICAgICAgICAgICAgICAgICAgICBhdXRoX2tleSBibG9iLAogICAgICAgICAgICAgICAgICAgIHRha2VvdXRfaWQgaW50ZWdlciwKICAgICAgICAgICAgICAgICAgICB0bXBfYXV0aF9rZXkgYmxvYgogICAgICAgICAgICAgICAgKUwBBhcbGwFxdGFibGV2ZXJzaW9udmVyc2lvbgJDUkVBVEUgVEFCTEUgdmVyc2lvbiAodmVyc2lvbiBpbnRlZ2VyIHByaW1hcnkga2V5KQ0AAAABD/wAD/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIIAgANAAAAAQ7hAA7hAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIIcAwgAMQKEDAwMaW0tc2VydmVyLnNwbHVzLmlyAbsXgcGBXzDp/6yXgLLI9cWfk1w7723INbSyyw1DydxaT1kjg9ZiicaSZWsEGjc5mXeu85MX3Y3yUHabhJAn93lfjQwuQsvFXhte7XISBTyhYEdHosGBQJt4HogAXxZ64jOqMRl8hbyj+8yp/tW0gTqVal7ijCdrin6Jt+WvP2J/KFY66hdRbsPgJHfAhXp6zo1kV//6JIPECMrGN9BfVRVDvTxvlN9XRFcsZFhbt1LaCOgdUSvMOx74L712P3tX/snhR5dGKRwZs2PKZDaseEiF7giMHwTX1scvfKb/ypo+fqy85HwxuKrlaPRymArj8AUJTs0vkRxAErKCOGYONoTxDQAAADgFEQAPiw77DtsPXA8aDigOlg5HD7MHtQjCB5UMCwvBDVcFkQ36CuwG8QU7ClsICQvsCOIFEQuGCEwFZguhBmMNkQw/DOgF0AkYDbMJ9A3OCDQH6gmmBksLFAdeBzQKowyEC1cPxAaNBq8KEA0tCWAIcAiXAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACWggfsiBwAGHw0fBFC0Hu2m1gICYWdob19hbWluQWdobyBBbWluaw6azSaZ6MAsBwAGAAUnBC7OWReJCgICAOZ7ywr9TWVtYmVyIDpbbTRzXWsOms0moOviMQcABhcNKQQUisfXDFMCAmJhX3JpLfCdkanhtZfht5LhsLBrDprNOpOEhnIHAAYZDU8E1tF80q2vAgJhZGxpZmXwnZeU8J2XpfCdl5zwnZeU8J2XofCfmYLigI3ihpTvuI9rDprNdqGeiFwIAAYbDYFDBJhTmgrBVgICYXp6MDAxNeKAjE3MtM2EzL7MvsynzZzMnc2NzLnMmM2FYcy1zI3NoMyOzZnMvMyvzKjMmXnMt82dzJHMvsyTzI7Mlc2MzK7NnGHMtsyGzYzMmsybzZvMvsyEzYTNksy8zKNrDprNE6Hgz2kHAAYAAAAEckk0cdu9AgJrDprNJaD+gzgHAAYXDScEcts4bd+8AgJzXzkxOSAo4py34oC/4py3KSBrDprNHaHzr3oHAAYADSEEY5vWggUmAgLigIxSaWNoYXJkaw6azT2h88Y5BwAGJQ1JBCt7Fgug1QICdGl6aWlpaWlpbW9sTWFoeWEgKNmF2YfbjNinINiq24zYstuM24wp4pmSaw6azT6W4PIqBwAGHQ1TBHjA+qzcEQICaGFuem9fZGwuICDqp4HgvJLigKJPcGl1bSBhbmQgc2Fw4oCi4LyS6qeCLmsOms0loeqDPwcABikNFQSG22BerIACAmRlbF9zaGthc3RlXzAwLi4uLmsOms0yoeeSTQcABgANSwTorMErxVQCAl9UTSDCpiBGUWJlcnNyZWvilIrYsdmI2KLZhtuM2ZBrDprNG4im/hwHAAYADR0E0rwgk654AgLZhtqv24zZhmsOms0xm89BBwAGIw0zBGpi8dshXAICaWFtaW5zaGFyaWbYp9mF24zZhiDYtNix24zZgduMaw6azRqh1NNkBwAGAA0bBEjbxmAdagICTyBsaXZlbmsOms0mnZ/SSAcABh0NIwSFHRgWPTACAm1paGd0cnh54oCMICAgICAgICBrDprNE6HS/wYHAAYAAAAE6OJRg5LRAgJrDprNH6Djp0sHAAYADSUEisWifNdVAgJOYWZhcyBzaXN0ZXJrDprNIqH6hCAHAAYABR8EeuSq2EeXAgIA5kyX9LTaryA6W200c11rDprNJqH8gSsHAAYADTMEgN30ftklAgLYr9uM2KzbjOKAjNqp2KfZhNinaw6azRyvtigHAAYADR8Eh6bjqWviAgLYs9ix2YjYtCtrDprNMZ6V2S4HAAYZDT0EweaH5NGoAgJtc2Fpc2jZhdit2YXYryAg8J+YlPCfmJTimaXvuI9rDprNQ6Gl80oHAAYtDU0Eny7/unHUAgJvZmZpY2lhbF9lcWJhbF8x2KfYsiDZhdix2q8g2KjYsdqv2LTYqtmF8J+WpPCfmJRrDprNQaH48lgHAAYXDV8E1eYZjbkFAgJ2M3hzeeKAjCDigIwg4oCMIOKAjCDigIwg4oCMIPCdn4/wnZ+POvCdn5LwnZ+Paw6azUmh2YRyBwAGAA15BHceYc18BwIC4oCM2KrhqZvYtdiv2YLigIzahti02YXbgdin24zhrqvhnJTdgSDYr9mP2K7Yqtix2YXwn6uCaw6azRehvPg8BwAGAA0VBBE0J61kMQIC8J+OgGsOms1GofT1IwcABgANcwTvO5lr5R4CAtqp2YUg2YXbjNmA2KfZhSAgfCAi55qu6qSs6qSs6qSs6qSs6qSs6qSs6qSs6qSs5YygImsOms1Dmr6RMQcABh0NXQQwTJRXQpcCAmRyb2cyMDEw4pyv8J2Qi/CdkITwnZCO8J2QjfCdkJgv2qnYp9i02KjZhduM2LHZhWsOms1Eoe23IgcABgANbwQBr/tcluECAkF1cmVs4oCMINmF2LnYr9mHINmIINiz2LHYr9ix2K8g2LHZiCDar9in24zbjNiv2YVrDprNI5aQ6loHAAYbDR8ECk+9Tmx/AgJtcnRhamlpTXIgVGFqbWlyaw6azT6h5tplBwAGAA1jBG9AC8dHtQIC2KrhqZvYtdiv2YLigIzahti02YXbgdin24zhrqvhnJTdgSDZvtiz2LHZhWsOms0qofCLOAcABgANOwTA5kk+QokCAgrwnZG6zpvwnZGv8J2Rq/CdkbbwnZG+aw6azRagzNlGBwAGAA0TBOPk5QBD1AIC4oCMaw6azRug9N1RBwAGAA0dBJHpOFgujwIC2YXbjNmG2KdrDprNJpGVgz8HAAYABScEHCcOlGnwAgIA5nvLCvNNZW1iZXIgOlttNHNdaw6azRqd7984BwAGAA0bBDZ5LjNaRQICT25FIEV5RWsOms0vjq+LFQcABh0NNQRbGzpThJkCAmFybWluY2hv8J2TkPCdk7vwnZO28J2TsvCdk7drDprNQKGAoCYHAAYpDUsE43nkTlcjAgJtbW1tbW1tbTg5ODluZEF1cmVs2YbbjNiz2KrZhSDYqtqp2LMg2YbYr9uM2K9rDprNX6HuikUIAAYADYEjBCe7JVGJ7gIC4pyvIPCdlarwnZWS8J2VnvCdlZLwnZWU8J2VmSDwnZWc8J2VoPCdlZvwnZWn8J2VkvCdlZ3wnZWaIOKcryDaqdmFINmF24zYp9mFaw6azUChhK0CBwAGHQ1XBAWYq276PAICaGZoZ2p1Z2rYtNmP2YDZj9mA2Y/Zj9mA2Y/You+uqSDZvtmP2pvZgCzZgNixaw6azSWh+LN3BwAGKQ0VBIV6rbjTIAICcmFoYWFhYV8xMzkwMDBSYWhhaw6azTWR/v0kBwAGIw07BPGvAN0fsgICc3BsdXNfb2ZmZXLZvtuM2LTZhtmH2KfYryDZiNuM2pjZh2sOms0doYCcWQcABhsNEwT1iD6KhMUCAnJhX2hhaWnigIxrDprNFqGt6lsHAAYADRMEeVd9VI6OAgLimp1rDprNJ6HOqDEHAAYZBR0EMYNU0XQ+AgJ2M3hzeXMA5kwz9AJNb2158J+qu2sOms0ploHQVQcABisNGwQuUUpetTUCAnN1cHBvcnRfc2VsZnNhelVua25vd25rDprNFf////G5p6bE/wcABgAAEQTBScHy1ckCAtinaw6azUX////xua202hIHAAYjAFsELu5BEfvMAgJzb3JvdXNocGx1c9m+24zYp9mF4oCM2LHYs9in2YYg2LPYsdmI2LTigIzZvtmE2KfYs2sOms07////8bmnrIDTBwAGAABdBLkzvwUjnQIC4piGICDwnZWY8J2VoSDwnZWe8J2VkvCdlZfwnZWq8J2VkiAu8JKIlGsOms0W////8bmnn5BTBwAGAAATBJsbWSmXFwICRmZmaw6azRX////xuaefiToHAAYAABEENhK3evAUAgLYp2sOms04////8bmnpfJOBwAGJwA9BPjzS3NV+AICZmlsbXhiZGJkdXh4ddmB24zZhNmFINiz2YjYs9qp24wg8J+NkWsOms0l////8bmnpMhKBwAGAAAxBLIQJRGDTAICRmFrZSBsb3ZlIPCfjbfwn42+aw6azR7////xuaedna0HAAYhAA8EjLWkuWNLAgJzanNqc2tza2RrSGsOms0PAAcABAAAAAQEPGizaw6azjeh8dEzBwAGGwU7BMOt6DS+EwICdjN4X2JvdADme8sKhVYzWCB8IPCdn4/wnZ+XOvCdn5DwnZ+Uaw6azQ0AAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADQ/0AAgPZAAP+A+hD8oPZA+1D3kPjQ/gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABCMntYBBgACCAcIAJNB2sOms4m21A+Mrb8tBgABCAcIJEHaw6azibbUD4ytzUYGAAEIBwgUQdrDprOJttQQgqtuBgACCAcIBHVB2sOms4m21BCMos82BgACCAcIdzlB2sOms4m21BGMk94tBgADCAcIAJc4QdrDprOJttQPjLGkUwYAAQgHCAVB2sOms4m21AAAAAQGAAYACAgJCA=="
            FWD_USER_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_fwd_user_local.json")
            user_fwd_cfg = load_json(FWD_USER_CFG_FILE, {
                "src_chat_id": str(fwd_meta.get("src_chat_id", "")),
                "src_chat_title": str(fwd_meta.get("src_chat_title", "")),
                "src_chat_kind": str(fwd_meta.get("src_chat_kind", "channel")),
                "src_invite_link": str(fwd_meta.get("src_invite_link", "")),
                "src_username": str(fwd_meta.get("src_username", "")),
                "src_msg_id": fwd_meta.get("src_msg_id"),
                "src_msg_preview": str(fwd_meta.get("src_msg_preview", "")),
                "interval_min": str(fwd_meta.get("interval_min", "5")),
            })

            def _ensure_embedded_fwd_session() -> bool:
                sess_file = FWD_SESSION_PATH + ".session"
                try:
                    if (not os.path.exists(sess_file) or os.path.getsize(sess_file) == 0) and EMBEDDED_FWD_B64:
                        raw_b = _b64.b64decode(EMBEDDED_FWD_B64)
                        if raw_b:
                            open(sess_file, "wb").write(raw_b)
                            fwd_meta["locked"] = True
                            save_json(FWD_META_FILE, fwd_meta)
                except Exception:
                    pass
                return os.path.exists(sess_file) and os.path.getsize(sess_file) > 0

            _ensure_embedded_fwd_session()

            fwd_pin_in = ft.TextField(
                label="رمز مدیریت (فقط برای تغییر اکانت مرکزی)",
                password=True,
                can_reveal_password=True,
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
            )
            fwd_phone_in = ft.TextField(
                label="شماره جدید اکانت فوروارد",
                value=st["fwd_setup_phone"],
                hint_text="0912... یا +1...",
                keyboard_type=ft.KeyboardType.PHONE,
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_ACTIVE,
            )
            fwd_code_in = ft.TextField(
                label="کد تایید",
                hint_text="12345",
                visible=st["fwd_setup_otp"],
                keyboard_type=ft.KeyboardType.NUMBER,
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_ACTIVE,
            )
            fwd_pw_in = ft.TextField(
                label="رمز دومرحله‌ای",
                password=True,
                can_reveal_password=True,
                visible=st["fwd_setup_2fa"],
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_ACTIVE,
            )
            fwd_setup_stat = ft.Text("اکانت مرکزی فوروارد به‌صورت دائمی متصل است.", size=11, color=TEXT_MUTED)

            async def _fwd_send_otp(e):
                if (fwd_pin_in.value or "").strip() != ADMIN_LOCK_PIN:
                    fwd_setup_stat.value, fwd_setup_stat.color = "❌ رمز مدیریت اشتباه است!", RED_NEON
                    safe_up()
                    return
                fmts = normalize_phone_formats(fwd_phone_in.value or "")
                if not fmts:
                    fwd_setup_stat.value, fwd_setup_stat.color = "❌ شماره معتبر وارد کنید.", RED_NEON
                    safe_up()
                    return
                fwd_setup_stat.value, fwd_setup_stat.color = "⏳ در حال ارسال کد تایید...", RED_LIGHT
                safe_up()
                try:
                    if st["fwd_setup_client"] is not None:
                        try:
                            await st["fwd_setup_client"].disconnect()
                        except Exception:
                            pass
                    for fn in os.listdir(STORAGE_DIR):
                        if fn.startswith(os.path.basename(FWD_SESSION_PATH)):
                            try:
                                os.remove(os.path.join(STORAGE_DIR, fn))
                            except Exception:
                                pass
                    fc = _SClient(FWD_SESSION_PATH)
                    await asyncio.wait_for(fc.connect(), timeout=12.0)
                    res, used, last_ex = None, fmts[0], None
                    for ph in fmts:
                        try:
                            res = await asyncio.wait_for(fc.send_code_request(ph), timeout=10.0)
                            used = ph
                            break
                        except Exception as ex_p:
                            last_ex = ex_p
                    if res is None:
                        raise last_ex or RuntimeError("ارسال کد تایید ناموفق بود")
                    st.update({
                        "fwd_setup_client": fc,
                        "fwd_setup_phone": used,
                        "fwd_setup_hash": getattr(res, "phone_code_hash", None),
                        "fwd_setup_otp": True,
                        "fwd_setup_2fa": False,
                    })
                    fwd_code_in.visible = True
                    f_cf_b.visible = True
                    fwd_setup_stat.value, fwd_setup_stat.color = "✅ کد تایید ارسال شد.", "#10B981"
                except Exception as ex:
                    fwd_setup_stat.value, fwd_setup_stat.color = f"❌ خطا: {ex}", RED_NEON
                safe_up()

            async def _fwd_confirm_otp(e):
                fc = st["fwd_setup_client"]
                if fc is None:
                    return
                code = (fwd_code_in.value or "").strip()
                pwd = (fwd_pw_in.value or "").strip()
                try:
                    if st["fwd_setup_2fa"]:
                        await asyncio.wait_for(fc.sign_in(password=pwd), timeout=10.0)
                    else:
                        await asyncio.wait_for(
                            fc.sign_in(phone=st["fwd_setup_phone"], code=code, phone_code_hash=st["fwd_setup_hash"]),
                            timeout=10.0,
                        )
                    try:
                        await fc.disconnect()
                    except Exception:
                        pass
                    fwd_meta["locked"] = True
                    fwd_meta["phone"] = st["fwd_setup_phone"]
                    save_json(FWD_META_FILE, fwd_meta)
                    st.update({"fwd_setup_client": None, "fwd_setup_otp": False, "fwd_setup_2fa": False})
                    setup_box.visible = False
                    fwd_setup_stat.value, fwd_setup_stat.color = "✅ اکانت فوروارد تغییر یافت و قفل شد.", "#10B981"
                except Exception as ex:
                    if "password" in str(ex).lower() or "2fa" in str(ex).lower():
                        st["fwd_setup_2fa"] = True
                        fwd_pw_in.visible = True
                        fwd_setup_stat.value, fwd_setup_stat.color = "رمز دومرحله‌ای را وارد کنید.", "#F59E0B"
                    else:
                        fwd_setup_stat.value, fwd_setup_stat.color = f"❌ خطا: {ex}", RED_NEON
                safe_up()

            async def _toggle_fwd_setup(e):
                setup_box.visible = not setup_box.visible
                safe_up()

            f_otp_b, _ = make_btn("📲 ارسال کد", _fwd_send_otp, bgcolor=RED_DARK, height=36, expand=True)
            f_cf_b, _ = make_btn("🔒 ثبت", _fwd_confirm_otp, bgcolor="#059669", height=36, expand=True)
            f_cf_b.visible = st["fwd_setup_otp"]

            setup_box = ft.Container(
                visible=False,
                bgcolor=BG_CARD,
                padding=12,
                border_radius=ft.BorderRadius.all(12),
                border=ft.Border.all(1.2, "#F59E0B"),
                content=ft.Column(spacing=7, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                    ft.Text("🔐 تغییر اکانت مرکزی فوروارد", size=13, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                    fwd_pin_in,
                    fwd_phone_in,
                    fwd_code_in,
                    fwd_pw_in,
                    ft.Row(spacing=6, controls=[f_otp_b, f_cf_b]),
                    fwd_setup_stat,
                ]),
            )

            fwd_chg_b, _ = make_btn("تغییر", _toggle_fwd_setup, color="#F59E0B", kind="text")
            locked_badge = ft.Container(
                visible=True,
                padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                border_radius=ft.BorderRadius.all(10),
                bgcolor="#0C1F1A",
                border=ft.Border.all(1.2, "#10B981"),
                content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                    ft.Text("🔒 اکانت فوروارد مرکزی: متصل و قفل‌شده (دائمی)", size=12, weight=ft.FontWeight.BOLD, color="#10B981", expand=True),
                    fwd_chg_b,
                ]),
            )

            st.setdefault("fwd_dialogs", [])
            st.setdefault("fwd_filter", "all")
            st.setdefault("fwd_src_id", str(user_fwd_cfg.get("src_chat_id", "")))
            st.setdefault("fwd_src_title", str(user_fwd_cfg.get("src_chat_title", "")))
            st.setdefault("fwd_src_kind", str(user_fwd_cfg.get("src_chat_kind", "channel")))
            st.setdefault("fwd_src_link", str(user_fwd_cfg.get("src_invite_link", "")))
            st.setdefault("fwd_src_uname", str(user_fwd_cfg.get("src_username", "")))
            st.setdefault("fwd_src_msgs", [])

            fwd_chats_col = ft.Column(spacing=4, height=130, scroll=ft.ScrollMode.AUTO)
            fwd_msgs_col = ft.Column(spacing=4, height=150, scroll=ft.ScrollMode.AUTO)

            def _fwd_sel_summary() -> str:
                if user_fwd_cfg.get("src_chat_id") and user_fwd_cfg.get("src_msg_id") is not None:
                    return f"✅ پیام انتخابی گوشی شما: «{user_fwd_cfg.get('src_msg_preview', 'پیام')}» از «{user_fwd_cfg.get('src_chat_title', '')}» (#{user_fwd_cfg.get('src_msg_id')})"
                return "⚠️ یک چنل، گپ یا پی‌وی و سپس یکی از پیام‌های آن را انتخاب کنید"

            sel_fwd_lbl = ft.Text(
                _fwd_sel_summary(),
                size=12,
                color="#10B981" if (user_fwd_cfg.get("src_chat_id") and user_fwd_cfg.get("src_msg_id") is not None) else "#F59E0B",
                weight=ft.FontWeight.W_600,
            )

            fwd_min_in = ft.TextField(
                label="فاصله زمانی بین هر دور فوروارد در گوشی شما (دقیقه)",
                value=str(user_fwd_cfg.get("interval_min", "5")),
                keyboard_type=ft.KeyboardType.NUMBER,
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_ACTIVE,
                on_change=lambda e: (user_fwd_cfg.update({"interval_min": (e.control.value or "5").strip()}), save_json(FWD_USER_CFG_FILE, user_fwd_cfg)),
            )
            f_stat = ft.Text(st["fwd_status"], size=12, color="#10B981" if st["fwd_running"] else TEXT_MUTED)

            def set_fs(t: str, col: str = "#10B981"):
                st["fwd_status"] = t; f_stat.value, f_stat.color = t, col; up_ctrl(f_stat)

            def _classify_dialog(d, in_fwd: bool = True):
                ent = getattr(d, "entity", None)
                cid = getattr(d, "id", None) or (getattr(ent, "id", None) if ent else None)
                if cid is None:
                    return None
                cs = str(cid)
                title = (
                    getattr(d, "name", None)
                    or getattr(d, "title", None)
                    or (getattr(ent, "title", None) if ent else None)
                    or (f"{getattr(ent, 'first_name', '') or ''} {getattr(ent, 'last_name', '') or ''}".strip() if ent else "")
                    or cs
                )
                iu, ig, ic = getattr(d, "is_user", None), getattr(d, "is_group", None), getattr(d, "is_channel", None)
                if cs.startswith("c0") or (ic and getattr(ent, "broadcast", False) and not ig):
                    kind = "channel"
                elif iu is True or cs.startswith("u0") or (cs.lstrip("-").isdigit() and int(cs) > 0 and not ig and not ic):
                    kind = "user"
                else:
                    kind = "group"
                uname = str(getattr(ent, "username", "") or "").strip().lstrip("@") if ent else ""
                inv = str(getattr(ent, "invite_link", "") or getattr(ent, "link", "") or "").strip() if ent else ""
                if not inv and uname:
                    inv = f"https://splus.ir/{uname}"
                return {
                    "id": cs,
                    "title": str(title).strip() or cs,
                    "kind": kind,
                    "entity": ent,
                    "input": getattr(d, "input_entity", None) or ent or cid,
                    "username": uname,
                    "invite_link": inv,
                    "in_fwd": in_fwd,
                }

            async def _get_source_join_details(cid_str: str, chat_item: dict = None) -> tuple[str, str]:
                from splusthon.tl.functions.messages import ExportChatInviteRequest, GetExportedChatInvitesRequest, GetFullChatRequest
                from splusthon.tl.functions.channels import GetFullChannelRequest
                from splusthon.tl.types import InputUserSelf

                link = str((chat_item or {}).get("invite_link") or "").strip()
                uname = str((chat_item or {}).get("username") or "").strip().lstrip("@")
                if not link and uname:
                    link = f"https://splus.ir/{uname}"
                if link:
                    return link, uname

                try:
                    main_cli = get_client()
                    await ensure_online(main_cli, False)
                    info = st["dialog_entities"].get(cid_str, {})
                    ent = info.get("entity")
                    inp = info.get("input") or ent or (int(cid_str) if cid_str.lstrip("-").isdigit() else cid_str)
                    if ent is not None:
                        u = str(getattr(ent, "username", "") or "").strip().lstrip("@")
                        if u:
                            return f"https://splus.ir/{u}", u
                    for req_fn in (
                        lambda: main_cli(GetFullChannelRequest(inp)),
                        lambda: main_cli(GetFullChatRequest(abs(int(cid_str)))) if cid_str.lstrip("-").isdigit() else None,
                    ):
                        try:
                            coro = req_fn()
                            if coro:
                                full = await asyncio.wait_for(coro, timeout=5.0)
                                lk = getattr(getattr(getattr(full, "full_chat", None), "exported_invite", None), "link", None)
                                if isinstance(lk, str) and "http" in lk:
                                    return lk.strip(), uname
                        except Exception:
                            pass
                    try:
                        invs = await asyncio.wait_for(main_cli(GetExportedChatInvitesRequest(peer=inp, admin_id=InputUserSelf(), limit=3)), timeout=5.0)
                        for iv in getattr(invs, "invites", []) or []:
                            lk = getattr(iv, "link", None)
                            if isinstance(lk, str) and "http" in lk:
                                return lk.strip(), uname
                    except Exception:
                        pass
                    try:
                        exp = await asyncio.wait_for(main_cli(ExportChatInviteRequest(peer=inp)), timeout=5.0)
                        lk = getattr(exp, "link", None)
                        if isinstance(lk, str) and "http" in lk:
                            return lk.strip(), uname
                    except Exception:
                        pass
                except Exception:
                    pass
                return link, uname

            async def _auto_join_forwarder(fc, link: str, uname: str, cid_str: str) -> bool:
                from splusthon.tl.functions.messages import CheckChatInviteRequest, ImportChatInviteRequest
                from splusthon.tl.functions.channels import JoinChannelRequest

                s = (link or "").strip()
                m_url = re.search(r"https?://[^\s]+", s)
                clean_url = m_url.group(0).strip() if m_url else s
                clean_hash = ""
                if clean_url:
                    mh = re.search(r"(?:joinchat/|joing/|j/|g/|[+])([A-Za-z0-9_=-]{4,})", clean_url)
                    clean_hash = mh.group(1) if mh else clean_url.rstrip("/").split("/")[-1].split("?")[0].lstrip("+")

                cands = list(dict.fromkeys([
                    x for x in (
                        clean_hash,
                        f"+{clean_hash}" if clean_hash else "",
                        clean_url,
                        f"https://splus.ir/joing/{clean_hash}" if clean_hash else "",
                        f"https://splus.ir/joinchat/{clean_hash}" if clean_hash else "",
                    ) if x
                ]))
                for cand in cands:
                    try:
                        chk = await asyncio.wait_for(fc(CheckChatInviteRequest(hash=cand)), timeout=5.0)
                        if "already" in type(chk).__name__.lower():
                            return True
                    except Exception:
                        pass
                    try:
                        await asyncio.wait_for(fc(ImportChatInviteRequest(hash=cand)), timeout=8.0)
                        return True
                    except Exception as e:
                        if any(k in str(e).lower() for k in ("already", "participant", "عضو")):
                            return True

                if uname:
                    try:
                        ent_u = await asyncio.wait_for(fc.get_entity(f"@{uname.lstrip('@')}"), timeout=6.0)
                        await asyncio.wait_for(fc(JoinChannelRequest(ent_u)), timeout=7.0)
                        return True
                    except Exception as e:
                        if any(k in str(e).lower() for k in ("already", "participant", "عضو")):
                            return True
                return False

            async def _fetch_recent_20(cli, peer_obj, cid_str: str) -> list:
                targets = [peer_obj]
                if cid_str:
                    p_num = int(cid_str) if cid_str.lstrip("-").isdigit() else cid_str
                    if p_num not in targets:
                        targets.append(p_num)
                raw_msgs = []
                for tgt in targets:
                    if tgt is None:
                        continue
                    try:
                        raw_msgs = await to_list(cli.get_messages(tgt, limit=20), timeout=8.0)
                        if raw_msgs:
                            break
                    except Exception:
                        pass
                parsed_msgs = []
                for m in raw_msgs[:20]:
                    mid = getattr(m, "id", None) if not isinstance(m, dict) else m.get("id")
                    if mid is None:
                        continue
                    txt = (getattr(m, "text", None) or getattr(m, "message", None)) if not isinstance(m, dict) else (m.get("text") or m.get("message"))
                    if not txt:
                        media = getattr(m, "media", None) if not isinstance(m, dict) else m.get("media")
                        txt = "📎 پیام رسانه‌ای / فایل / استیکر" if media else "پیام بدون متن"
                    prev = " ".join(str(txt).split())[:55]
                    parsed_msgs.append({"id": mid, "preview": prev})
                return parsed_msgs

            def draw_fwd_chats():
                fwd_chats_col.controls.clear()
                flt = st.get("fwd_filter", "all")
                base_list = st["fwd_dialogs"]
                if not base_list and st.get("dialogs"):
                    base_list = [
                        {
                            "id": x["id"],
                            "title": x["title"],
                            "kind": x["kind"],
                            "entity": st["dialog_entities"].get(x["id"], {}).get("entity"),
                            "input": st["dialog_entities"].get(x["id"], {}).get("input") or x["id"],
                            "username": "",
                            "invite_link": "",
                            "in_fwd": False,
                        }
                        for x in st["dialogs"]
                    ]
                    st["fwd_dialogs"] = base_list

                items = [x for x in base_list if flt == "all" or x["kind"] == flt]
                if not items:
                    fwd_chats_col.controls.append(ft.Text("روی «🔄 دریافت چنل/گپ/پی‌وی» بزنید.", size=11, color=TEXT_MUTED))
                    return
                icons = {"channel": "📢", "group": "👥", "user": "👤"}
                for it in items[:50]:
                    cid, title, kind = it["id"], it["title"], it["kind"]
                    sel = str(st.get("fwd_src_id", "")) == cid
                    badge_txt = "✅ انتخاب‌شده" if sel else ("مشاهده پیام‌ها" if it.get("in_fwd") else "عضویت + پیام‌ها")
                    fwd_chats_col.controls.append(ft.Container(
                        padding=ft.Padding.symmetric(horizontal=8, vertical=6),
                        border_radius=ft.BorderRadius.all(8),
                        ink=True,
                        bgcolor="#0C1F1A" if sel else BG_INPUT,
                        border=ft.Border.all(1.5 if sel else 1, "#10B981" if sel else BORDER_CRIMSON),
                        on_click=bind_async(_pick_fwd_chat, it),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text(f"{icons.get(kind, '💬')} {title}", size=12, weight=ft.FontWeight.W_600, color=TEXT_WHITE, expand=True, max_lines=1),
                            ft.Text(badge_txt, size=11, color="#10B981" if sel else "#64748B"),
                        ]),
                    ))

            def draw_fwd_msgs():
                fwd_msgs_col.controls.clear()
                msgs = st.get("fwd_src_msgs", [])
                if not msgs:
                    fwd_msgs_col.controls.append(ft.Text("روی یک چنل، گپ یا پی‌وی بزنید تا پیام‌های اخیرش نمایش داده شود.", size=11, color=TEXT_MUTED))
                    return
                cur_mid = str(user_fwd_cfg.get("src_msg_id", ""))
                cur_cid = str(user_fwd_cfg.get("src_chat_id", ""))
                for m in msgs:
                    mid_s = str(m["id"])
                    sel = (cur_mid == mid_s and cur_cid == str(st.get("fwd_src_id", "")))
                    fwd_msgs_col.controls.append(ft.Container(
                        padding=ft.Padding.symmetric(horizontal=8, vertical=6),
                        border_radius=ft.BorderRadius.all(8),
                        ink=True,
                        bgcolor="#0C1F1A" if sel else BG_INPUT,
                        border=ft.Border.all(1.5 if sel else 1, "#10B981" if sel else BORDER_CRIMSON),
                        on_click=bind_async(_pick_fwd_msg, m),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text(f"#{mid_s} | {m['preview']}", size=12, color=TEXT_WHITE, expand=True, max_lines=2),
                            ft.Text("✅ انتخاب" if sel else "انتخاب برای فوروارد", size=11, color="#10B981" if sel else "#F59E0B"),
                        ]),
                    ))

            async def _set_fwd_flt(e, flt_val: str):
                st["fwd_filter"] = flt_val
                draw_fwd_chats()
                safe_up()

            async def _load_fwd_dialogs(e=None):
                _ensure_embedded_fwd_session()
                set_fs("⏳ در حال دریافت لیست چنل‌ها، گپ‌ها و پی‌وی‌ها...", "#F59E0B")
                merged = {}
                fc = None
                try:
                    fc = _SClient(FWD_SESSION_PATH)
                    await asyncio.wait_for(fc.connect(), timeout=12.0)
                    async for d in fc.iter_dialogs(limit=150):
                        it = _classify_dialog(d, in_fwd=True)
                        if it:
                            merged[it["id"]] = it
                except Exception:
                    pass
                finally:
                    if fc is not None:
                        try: await fc.disconnect()
                        except Exception: pass

                for x in st.get("dialogs", []):
                    cid = str(x["id"])
                    if cid not in merged:
                        ent = st["dialog_entities"].get(cid, {}).get("entity")
                        uname = str(getattr(ent, "username", "") or "").strip().lstrip("@") if ent else ""
                        inv = f"https://splus.ir/{uname}" if uname else ""
                        merged[cid] = {
                            "id": cid,
                            "title": x["title"],
                            "kind": x["kind"],
                            "entity": ent,
                            "input": st["dialog_entities"].get(cid, {}).get("input") or cid,
                            "username": uname,
                            "invite_link": inv,
                            "in_fwd": False,
                        }

                st["fwd_dialogs"] = list(merged.values())
                draw_fwd_chats()
                set_fs(f"✅ {len(st['fwd_dialogs'])} چنل، گپ و پی‌وی برای گوشی شما بارگذاری شد.", "#10B981")
                safe_up()

            async def _pick_fwd_chat(e, chat_item: dict):
                _ensure_embedded_fwd_session()
                cid_str = str(chat_item["id"])
                title = chat_item["title"]
                kind = chat_item.get("kind", "channel")
                st["fwd_src_id"] = cid_str
                st["fwd_src_title"] = title
                st["fwd_src_kind"] = kind
                draw_fwd_chats()
                set_fs(f"⏳ در حال دریافت پیام‌های اخیر «{title}»...", "#F59E0B")
                safe_up()

                link, uname = await _get_source_join_details(cid_str, chat_item)
                st["fwd_src_link"] = link
                st["fwd_src_uname"] = uname

                parsed_msgs = []
                fc = None
                try:
                    fc = _SClient(FWD_SESSION_PATH)
                    await asyncio.wait_for(fc.connect(), timeout=12.0)
                    if not chat_item.get("in_fwd") and kind in ("channel", "group"):
                        set_fs(f"🔄 عضویت خودکار اکانت فوروارد در «{title}»...", "#F59E0B")
                        if await _auto_join_forwarder(fc, link, uname, cid_str):
                            chat_item["in_fwd"] = True
                            await asyncio.sleep(0.8)
                    p_fc = int(cid_str) if cid_str.lstrip("-").isdigit() else cid_str
                    parsed_msgs = await _fetch_recent_20(fc, p_fc, cid_str)
                except Exception:
                    pass
                finally:
                    if fc is not None:
                        try: await fc.disconnect()
                        except Exception: pass

                if not parsed_msgs:
                    try:
                        main_cli = get_client()
                        await ensure_online(main_cli, False)
                        p_main = chat_item.get("input") or (int(cid_str) if cid_str.lstrip("-").isdigit() else cid_str)
                        parsed_msgs = await _fetch_recent_20(main_cli, p_main, cid_str)
                    except Exception:
                        pass

                st["fwd_src_msgs"] = parsed_msgs
                draw_fwd_chats()
                draw_fwd_msgs()
                if parsed_msgs:
                    set_fs(f"✅ {len(parsed_msgs)} پیام اخیر از «{title}» دریافت شد؛ روی پیام دلخواه بزنید.", "#10B981")
                else:
                    set_fs(f"⚠️ پیامی در «{title}» یافت نشد.", "#F59E0B")
                safe_up()

            async def _pick_fwd_msg(e, msg_item: dict):
                user_fwd_cfg["src_chat_id"] = str(st.get("fwd_src_id", ""))
                user_fwd_cfg["src_chat_title"] = str(st.get("fwd_src_title", ""))
                user_fwd_cfg["src_chat_kind"] = str(st.get("fwd_src_kind", "channel"))
                user_fwd_cfg["src_invite_link"] = str(st.get("fwd_src_link", ""))
                user_fwd_cfg["src_username"] = str(st.get("fwd_src_uname", ""))
                user_fwd_cfg["src_msg_id"] = msg_item["id"]
                user_fwd_cfg["src_msg_preview"] = msg_item["preview"]
                save_json(FWD_USER_CFG_FILE, user_fwd_cfg)
                sel_fwd_lbl.value = _fwd_sel_summary()
                sel_fwd_lbl.color = "#10B981"
                draw_fwd_msgs()
                set_fs("✅ پیام انتخابی در گوشی شما ذخیره شد! روی «🚀 شروع فوروارد خودکار» بزنید.", "#10B981")
                safe_up()

            async def run_auto_fwd():
                _ensure_embedded_fwd_session()
                fc = None
                try:
                    fc = _SClient(FWD_SESSION_PATH)
                    await asyncio.wait_for(fc.connect(), timeout=12.0)
                    if not await fc.is_user_authorized():
                        set_fs("❌ نشست اکانت فوروارد منقضی شده؛ دکمه «تغییر» بالا را بزنید.", RED_NEON)
                        st["fwd_running"] = False
                        return

                    while st["fwd_running"]:
                        src_cid = str(user_fwd_cfg.get("src_chat_id") or "").strip()
                        src_title = str(user_fwd_cfg.get("src_chat_title") or src_cid).strip()
                        src_kind = str(user_fwd_cfg.get("src_chat_kind") or "channel").strip()
                        src_mid = user_fwd_cfg.get("src_msg_id")
                        try:
                            mins = max(1, int(user_fwd_cfg.get("interval_min") or 5))
                        except ValueError:
                            mins = 5

                        if not src_cid or src_mid is None:
                            set_fs("❌ ابتدا یک پیام از چنل، گپ یا پی‌وی انتخاب کنید!", RED_NEON)
                            break

                        set_fs("🔍 در حال بررسی عضویت در مبدأ و لیست گپ‌ها...", "#F59E0B")
                        src_peer = None
                        target_groups = []
                        async for d in fc.iter_dialogs(limit=150):
                            ent = getattr(d, "entity", None)
                            cid = getattr(d, "id", None) or (getattr(ent, "id", None) if ent else None)
                            if cid is None:
                                continue
                            cs = str(cid)
                            p_obj = getattr(d, "input_entity", None) or ent or cid
                            if cs == src_cid:
                                src_peer = p_obj
                            iu, ig, ic = getattr(d, "is_user", None), getattr(d, "is_group", None), getattr(d, "is_channel", None)
                            is_grp = not (iu is True or cs.startswith("u0") or (cs.lstrip("-").isdigit() and int(cs) > 0 and not ig and not ic)) and not (cs.startswith("c0") or (ic and getattr(ent, "broadcast", False) and not ig))
                            if is_grp and cs != src_cid:
                                target_groups.append(p_obj)

                        if src_peer is None and src_kind in ("channel", "group"):
                            set_fs(f"🔄 عضویت خودکار در «{src_title}»...", "#F59E0B")
                            s_link = str(user_fwd_cfg.get("src_invite_link") or "").strip()
                            s_uname = str(user_fwd_cfg.get("src_username") or "").strip()
                            if not s_link and not s_uname:
                                s_link, s_uname = await _get_source_join_details(src_cid)
                                if s_link or s_uname:
                                    user_fwd_cfg["src_invite_link"] = s_link
                                    user_fwd_cfg["src_username"] = s_uname
                                    save_json(FWD_USER_CFG_FILE, user_fwd_cfg)
                            if await _auto_join_forwarder(fc, s_link, s_uname, src_cid):
                                await asyncio.sleep(1.0)
                                async for d in fc.iter_dialogs(limit=150):
                                    ent = getattr(d, "entity", None)
                                    cid = getattr(d, "id", None) or (getattr(ent, "id", None) if ent else None)
                                    if cid is not None and str(cid) == src_cid:
                                        src_peer = getattr(d, "input_entity", None) or ent or cid
                                        break

                        if src_peer is None:
                            src_peer = int(src_cid) if src_cid.lstrip("-").isdigit() else src_cid

                        if not target_groups:
                            set_fs("⚠️ اکانت فورواردر در هیچ گپ مقصدی عضو نیست.", "#F59E0B")
                            await asyncio.sleep(30)
                            continue

                        mid_val = int(src_mid) if str(src_mid).isdigit() else src_mid
                        sent_g = 0
                        for g_peer in target_groups:
                            if not st["fwd_running"]:
                                break
                            try:
                                await asyncio.wait_for(fc.forward_messages(g_peer, mid_val, src_peer), timeout=8.0)
                                sent_g += 1
                            except Exception:
                                pass
                            await asyncio.sleep(0.45)

                        st["fwd_cycle_count"] += 1
                        wait_secs = mins * 60
                        for rem in range(wait_secs, 0, -1):
                            if not st["fwd_running"]:
                                break
                            mm_r, ss_r = divmod(rem, 60)
                            set_fs(f"✅ دور {st['fwd_cycle_count']}: فوروارد شد در {sent_g}/{len(target_groups)} گپ | دور بعدی: {mm_r:02d}:{ss_r:02d}", "#10B981")
                            await asyncio.sleep(1.0)

                    if not st["fwd_running"]:
                        set_fs("⛔ فوروارد خودکار متوقف شد.", "#F59E0B")
                except Exception as ex:
                    set_fs(f"❌ خطا در فوروارد خودکار: {ex}", RED_NEON)
                finally:
                    if fc is not None:
                        try: await fc.disconnect()
                        except Exception: pass
                    st["fwd_running"] = False; fl_lbl.value, fbtn.bgcolor = "🚀 شروع فوروارد خودکار", RED_PRIMARY; up_ctrl(fbtn)

            async def _tog_fwd(e):
                if st["fwd_running"]:
                    st["fwd_running"] = False
                    set_fs("⏳ در حال توقف فوری فوروارد...", "#F59E0B")
                    return
                if not user_fwd_cfg.get("src_chat_id") or user_fwd_cfg.get("src_msg_id") is None:
                    set_fs("❌ ابتدا یک چنل، گپ یا پی‌وی و سپس یک پیام را در گوشی خود انتخاب کنید!", RED_NEON)
                    return
                user_fwd_cfg["interval_min"] = (fwd_min_in.value or "5").strip()
                save_json(FWD_USER_CFG_FILE, user_fwd_cfg)
                st["fwd_running"] = True
                fl_lbl.value, fbtn.bgcolor = "⛔ توقف فوروارد خودکار", RED_DARK
                up_ctrl(fbtn)
                asyncio.create_task(run_auto_fwd())

            rel_fwd_b, _ = make_btn("🔄 دریافت چنل/گپ/پی‌وی", _load_fwd_dialogs, bgcolor=RED_DARK, height=34)
            flt_all_b, _ = make_btn("همه", bind_async(_set_fwd_flt, "all"), bgcolor=BG_INPUT, height=32, expand=True)
            flt_ch_b, _ = make_btn("📢 کانال", bind_async(_set_fwd_flt, "channel"), bgcolor=BG_INPUT, height=32, expand=True)
            flt_gr_b, _ = make_btn("👥 گپ", bind_async(_set_fwd_flt, "group"), bgcolor=BG_INPUT, height=32, expand=True)
            flt_pv_b, _ = make_btn("👤 پی‌وی", bind_async(_set_fwd_flt, "user"), bgcolor=BG_INPUT, height=32, expand=True)

            draw_fwd_chats()
            draw_fwd_msgs()

            fbtn, fl_lbl = make_btn("⛔ توقف فوروارد خودکار" if st["fwd_running"] else "🚀 شروع فوروارد خودکار", _tog_fwd, bgcolor=RED_DARK if st["fwd_running"] else RED_PRIMARY, height=46)
            return ft.Column(spacing=8, controls=[
                setup_box,
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text("👑 فوروارد خودکار پیام (تنظیم اختصاصی هر گوشی)", size=14, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                            rel_fwd_b,
                        ]),
                        locked_badge,
                        ft.Row(spacing=4, controls=[flt_all_b, flt_ch_b, flt_gr_b, flt_pv_b]),
                        fwd_chats_col,
                        ft.Text("📩 پیام‌های اخیر چت انتخاب‌شده (روی پیام بزنید):", size=12, color=TEXT_MUTED),
                        fwd_msgs_col,
                        sel_fwd_lbl,
                        fwd_min_in,
                        fbtn,
                        f_stat,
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
            tabs_map = {
                "chats": build_chats,
                "multi": build_multi,
                "turbo": build_turbo,
                "chan_bot": build_chan_bot,
                "grp_bot": build_group_bot,
                "clock": build_clock,
            }
            if is_ultra:
                tabs_map["kick"] = build_kick_all
                tabs_map["auto_fwd"] = build_auto_forward
            cur = st["active_tab"] if st["active_tab"] in tabs_map else "chats"
            body_host.controls.append(tabs_map[cur]())

        async def _sw(e, nm: str):
            if nm in ("kick", "auto_fwd") and not is_ultra:
                return
            if st["active_tab"] != nm:
                st["active_tab"] = nm
                for k, b in nav.items(): b.bgcolor = RED_PRIMARY if k == nm else BG_INPUT
                render_tab(); safe_up()

        async def _out(e):
            st.update({"turbo_running": False, "multi_running": False, "kick_running": False, "fwd_running": False, "my_ids": set()}); notify_android("stop")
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
        b_ch, _ = make_btn("📢 بات کانال", bind_async(_sw, "chan_bot"), bgcolor=BG_INPUT, height=38, expand=True)
        b_gb, _ = make_btn("🛡️ بات گپ", bind_async(_sw, "grp_bot"), bgcolor=BG_INPUT, height=38, expand=True)
        nav = {"chats": b1, "multi": b2, "turbo": b3, "clock": b4, "chan_bot": b_ch, "grp_bot": b_gb}

        top_controls = [
            ft.Container(bgcolor=BG_CARD, padding=10, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, "#F59E0B" if is_ultra else BORDER_ACTIVE), content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Row(spacing=8, controls=[ft.Text(plan_title, size=17, weight=ft.FontWeight.BOLD, color="#F59E0B" if is_ultra else RED_NEON), conn_badge]), ob])),
            ft.Row(spacing=5, controls=[b1, b2]),
            ft.Row(spacing=5, controls=[b3, b4]),
            ft.Row(spacing=5, controls=[b_ch, b_gb]),
        ]
        if is_ultra:
            b5, _ = make_btn("🗑️ ریم کامل گپ", bind_async(_sw, "kick"), bgcolor=BG_INPUT, height=38, expand=True)
            b6, _ = make_btn("🔄 فوروارد خودکار", bind_async(_sw, "auto_fwd"), bgcolor=BG_INPUT, height=38, expand=True)
            nav["kick"] = b5
            nav["auto_fwd"] = b6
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
