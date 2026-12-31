# V3X_OTA_ENABLE
import asyncio, datetime, hashlib, importlib, inspect, json, os, pkgutil, platform, random, re, sqlite3, subprocess, tempfile, time, urllib.request
import flet as ft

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

APP_VERSION, WEBSITE_URL, LICENSE_URL, CREATOR_ID = "9.6.6", "https://v3xsys.pages.dev/", "https://selfbot-license.krymyhady314.workers.dev", "@V3XSYS"
ADMIN_LOCK_PIN = "Hadi2026"

BG_GALAXY, BG_CARD, BG_INPUT = "#030306", "#0A0A12", "#12121D"
RED_PRIMARY, RED_DARK, RED_NEON, RED_LIGHT = "#DC2626", "#991B1B", "#FF1E42", "#EF4444"
BORDER_CRIMSON, BORDER_ACTIVE, TEXT_WHITE, TEXT_MUTED = "#450A0A", "#EF4444", "#FFFFFF", "#CBD5E1"
TEHRAN_TZ = datetime.timezone(datetime.timedelta(hours=3, minutes=30))

# === V3X_RGB_THEME_BEGIN ===
# تم زنده RGB: تغییر بسیار نرم و تدریجی رنگ‌ها (۱ درجه در هر تیک) بدون هیچ تغییر شکل/آیکون/چیدمان.
_V3X_RGB_CYCLE_SEC = 90.0   # یک دور کامل طیف در ۹۰ ثانیه (آرام و بسیار روان)
_V3X_RGB_TICK_SEC = 0.6     # سبک برای جلوگیری از کندی حلقه رویداد و پاسخ فوری قابلیت‌ها
_V3X_RGB_BASE_ROLES = {
    "primary": "#DC2626", "dark": "#991B1B", "dark2": "#881337", "neon": "#FF1E42",
    "light": "#EF4444", "border": "#450A0A", "deep_border": "#7F1D1D",
    "galaxy": "#030306", "card": "#0A0A12", "surface": "#14141B", "surface2": "#121217",
    "input": "#12121D", "sel_bg": "#1C0A10", "off_bg": "#180A10", "off_btn_bg": "#26080E",
}
_V3X_RGB_CURRENT = {k: v.upper() for k, v in _V3X_RGB_BASE_ROLES.items()}
_V3X_RGB_STATE = {"started": time.monotonic(), "task": None, "last_tick": 0.0}

def _v3x_hsv_hex(h, s, v):
    import colorsys
    r, g, b = colorsys.hsv_to_rgb((h % 360.0) / 360.0, max(0.0, min(1.0, s)), max(0.0, min(1.0, v)))
    return f"#{int(round(r * 255)):02X}{int(round(g * 255)):02X}{int(round(b * 255)):02X}"

def _v3x_theme_palette(hue):
    h = hue % 360.0
    return {
        "primary": _v3x_hsv_hex(h, 0.80, 0.80),
        "dark": _v3x_hsv_hex(h, 0.72, 0.44),
        "dark2": _v3x_hsv_hex(h, 0.68, 0.36),
        "neon": _v3x_hsv_hex(h, 0.82, 1.00),
        "light": _v3x_hsv_hex(h, 0.58, 0.96),
        "border": _v3x_hsv_hex(h, 0.68, 0.25),
        "deep_border": _v3x_hsv_hex(h, 0.70, 0.34),
        "galaxy": _v3x_hsv_hex(h, 0.40, 0.026),
        "card": _v3x_hsv_hex(h, 0.38, 0.058),
        "surface": _v3x_hsv_hex(h, 0.36, 0.078),
        "surface2": _v3x_hsv_hex(h, 0.38, 0.065),
        "input": _v3x_hsv_hex(h, 0.34, 0.108),
        "sel_bg": _v3x_hsv_hex(h, 0.45, 0.115),
        "off_bg": _v3x_hsv_hex(h, 0.42, 0.130),
        "off_btn_bg": _v3x_hsv_hex(h, 0.44, 0.155),
    }

_V3X_RGB_COLOR_ATTRS = (
    "color", "bgcolor", "border_color", "focused_border_color", "disabled_border_color",
    "icon_color", "text_color", "fill_color", "cursor_color", "selection_color",
    "label_color", "check_color", "active_color",
)
_V3X_RGB_CHILD_ATTRS = (
    "controls", "content", "actions", "leading", "title", "subtitle", "trailing",
    "header", "footer", "body", "drawer", "appbar", "navigation_bar", "bottom_app_bar",
    "floating_action_button", "overlay", "border", "focused_border", "disabled_border",
    "error_border", "label_style", "text_style", "hint_style", "helper_style",
    "error_style", "counter_style", "prefix_style", "suffix_style", "title_text_style",
    "tooltip_style", "top", "right", "bottom", "left",
)

def _v3x_recolor_control_tree(obj, mapping, seen):
    if obj is None or isinstance(obj, (str, bytes, int, float, bool)):
        return
    if isinstance(obj, (list, tuple, set)):
        for item in obj:
            _v3x_recolor_control_tree(item, mapping, seen)
        return
    oid = id(obj)
    if oid in seen:
        return
    seen.add(oid)
    for attr in _V3X_RGB_COLOR_ATTRS:
        try:
            val = getattr(obj, attr, None)
        except Exception:
            continue
        if isinstance(val, str):
            nv = mapping.get(val.upper())
            if nv and nv != val:
                try:
                    setattr(obj, attr, nv)
                except Exception:
                    pass
    for attr in _V3X_RGB_CHILD_ATTRS:
        try:
            val = getattr(obj, attr, None)
        except Exception:
            continue
        if val is None or isinstance(val, (str, bytes, int, float, bool)):
            continue
        _v3x_recolor_control_tree(val, mapping, seen)

def _v3x_rgb_apply_tick(page=None, hue_override=None):
    global BG_GALAXY, BG_CARD, BG_INPUT, RED_PRIMARY, RED_DARK, RED_NEON, RED_LIGHT, BORDER_CRIMSON, BORDER_ACTIVE
    now = time.monotonic()
    if hue_override is not None:
        hue = float(hue_override) % 360.0
    else:
        hue = ((now - _V3X_RGB_STATE["started"]) * (360.0 / _V3X_RGB_CYCLE_SEC)) % 360.0
    new_pal = _v3x_theme_palette(hue)
    mapping = {}
    for role, old_hex in _V3X_RGB_CURRENT.items():
        mapping[str(old_hex).upper()] = new_pal[role]
    for role, base_hex in _V3X_RGB_BASE_ROLES.items():
        mapping[str(base_hex).upper()] = new_pal[role]
    RED_PRIMARY = new_pal["primary"]
    RED_DARK = new_pal["dark"]
    RED_NEON = new_pal["neon"]
    RED_LIGHT = new_pal["light"]
    BORDER_ACTIVE = new_pal["light"]
    BORDER_CRIMSON = new_pal["border"]
    BG_GALAXY = new_pal["galaxy"]
    BG_CARD = new_pal["card"]
    BG_INPUT = new_pal["input"]
    _V3X_RGB_CURRENT.clear()
    _V3X_RGB_CURRENT.update(new_pal)
    _V3X_RGB_STATE["last_tick"] = now
    if page is not None:
        try:
            seen = set()
            for ctrl in list(getattr(page, "controls", None) or []):
                _v3x_recolor_control_tree(ctrl, mapping, seen)
            for ctrl in list(getattr(page, "overlay", None) or []):
                _v3x_recolor_control_tree(ctrl, mapping, seen)
            try:
                page.bgcolor = BG_GALAXY
            except Exception:
                pass
        except Exception:
            pass
    return new_pal

async def _v3x_rgb_theme_loop(page):
    await asyncio.sleep(1.2)  # اجازه به رندر فوری اولین فریم و صفحه اصلی قبل از شروع حلقهٔ رنگ
    while True:
        await asyncio.sleep(_V3X_RGB_TICK_SEC)
        try:
            if getattr(page, "_v3x_closed", False):
                break
            if getattr(page, "_v3x_paused", False):
                continue
            _v3x_rgb_apply_tick(page)
            page.update()
        except asyncio.CancelledError:
            raise
        except Exception:
            pass

def _v3x_start_rgb_theme(page):
    _V3X_RGB_STATE["started"] = time.monotonic()
    page._v3x_paused = False
    page._v3x_closed = False

    def _on_lifecycle(e):
        try:
            st_val = str(getattr(e, "data", "") or getattr(e, "state", "") or "").lower()
            if any(k in st_val for k in ("pause", "hide", "detach", "inactive")):
                page._v3x_paused = True
            elif "resume" in st_val:
                page._v3x_paused = False
                try:
                    page.update()
                except Exception:
                    pass
        except Exception:
            pass

    def _on_closed(_e=None):
        try:
            page._v3x_closed = True
            t = _V3X_RGB_STATE.get("task")
            if t is not None and not t.done():
                t.cancel()
        except Exception:
            pass

    try:
        if hasattr(page, "on_app_lifecycle_state_change"):
            page.on_app_lifecycle_state_change = _on_lifecycle
        if hasattr(page, "on_disconnect"):
            page.on_disconnect = _on_closed
        if hasattr(page, "on_close"):
            page.on_close = _on_closed
    except Exception:
        pass

    old = _V3X_RGB_STATE.get("task")
    if old is not None and not old.done():
        try:
            old.cancel()
        except Exception:
            pass
    try:
        _V3X_RGB_STATE["task"] = asyncio.create_task(_v3x_rgb_theme_loop(page))
    except Exception:
        _V3X_RGB_STATE["task"] = None
# === V3X_RGB_THEME_END ===

STORAGE_DIR = os.getenv("FLET_APP_STORAGE_DATA") or tempfile.gettempdir()
os.makedirs(STORAGE_DIR, exist_ok=True)
DEV_FILE, LIC_FILE, SESSION_PATH = os.path.join(STORAGE_DIR, "v3x_dev.txt"), os.path.join(STORAGE_DIR, "v3x_lic.json"), os.path.join(STORAGE_DIR, "v3x_splus")
SAVED_MSGS_FILE, CLOCK_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_saved_msgs.json"), os.path.join(STORAGE_DIR, "v3x_clock_cfg.json")
FWD_SESSION_PATH, FWD_META_FILE = os.path.join(STORAGE_DIR, "v3x_fwd_locked"), os.path.join(STORAGE_DIR, "v3x_fwd_meta.json")
CHAN_SCHED_FILE, GRP_BOT_FILE = os.path.join(STORAGE_DIR, "v3x_chan_sched.json"), os.path.join(STORAGE_DIR, "v3x_grp_bot.json")
EDIT_MSG_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_edit_msg_cfg.json")
ENEMY_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_enemy_cfg.json")
OFFLINE_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_offline_cfg.json")
LAST_PLATFORM_FILE = os.path.join(STORAGE_DIR, "v3x_last_platform.txt")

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

# نکته: کتابخانه سنگین splusthon عمداً در بالای فایل import نمی‌شود تا پنجره برنامه
# در کسری از ثانیه باز شود؛ این کتابخانه در پس‌زمینه prefetch و هنگام ساخت کلاینت lazy import می‌شود.

# === V3X_DIRECT_UPLOAD_BEGIN ===
import ssl as _v3x_ssl, shutil as _v3x_shutil
import math
import urllib.parse

_SPLUS_FILE_DCS = None

async def _get_soroush_file_dcs(client):
    global _SPLUS_FILE_DCS
    if _SPLUS_FILE_DCS is not None:
        return _SPLUS_FILE_DCS
    from splusthon.tl.functions.help import GetConfigRequest
    dcs = []
    try:
        cfg = await client(GetConfigRequest())
        cur_dc = getattr(client.session, 'dc_id', 1)
        for dc in getattr(cfg, 'dc_options', []):
            if getattr(dc, 'ipv6', False):
                continue
            if getattr(dc, 'media_only', False) or int(getattr(dc, 'id', 0)) != int(cur_dc):
                dcs.append(dc)
        dcs.sort(key=lambda d: (0 if getattr(d, 'media_only', False) else 1, int(getattr(d, 'id', 99))))
    except Exception:
        pass
    _SPLUS_FILE_DCS = dcs
    return dcs

async def _upload_to_file_server(client, file_path):
    from splusthon.tl.functions.upload import SaveFilePartRequest
    from splusthon.tl.types import InputFile
    from splusthon.network import MTProtoSender
    file_size = os.path.getsize(file_path)
    part_size = 512 * 1024
    total_parts = math.ceil(file_size / part_size)
    file_id = random.randint(1, 2 ** 62 - 1)
    file_name = os.path.basename(file_path)
    with open(file_path, 'rb') as f:
        chunks = [f.read(part_size) for _ in range(total_parts)]
    file_dcs = await _get_soroush_file_dcs(client)
    last_err = None
    for dc in file_dcs:
        dc_id = int(getattr(dc, 'id', 2))
        try:
            sender = await client._borrow_exported_sender(dc_id)
            try:
                for idx, chunk in enumerate(chunks):
                    await sender.send(SaveFilePartRequest(file_id=file_id, file_part=idx, bytes=chunk))
                return InputFile(id=file_id, parts=total_parts, name=file_name, md5_checksum='')
            finally:
                try:
                    await client._return_exported_sender(sender)
                except Exception:
                    pass
        except Exception as e:
            last_err = e
        direct_sender = None
        try:
            direct_sender = MTProtoSender(client.session.auth_key, loggers=client._log)
            conn = client._connection(dc.ip_address, dc.port, dc_id, loggers=client._log, proxy=getattr(client, '_proxy', None))
            await direct_sender.connect(conn)
            for idx, chunk in enumerate(chunks):
                await direct_sender.send(SaveFilePartRequest(file_id=file_id, file_part=idx, bytes=chunk))
            return InputFile(id=file_id, parts=total_parts, name=file_name, md5_checksum='')
        except Exception as e:
            last_err = e
        finally:
            if direct_sender:
                try:
                    await direct_sender.disconnect()
                except Exception:
                    pass
    raise RuntimeError(f'آپلود روی سرور فایل انجام نشد: {last_err}')

_V3X_UPLOAD_LOCK = asyncio.Lock()

async def _v3x_direct_upload(cli, file_path: str):
    if getattr(cli, "_is_telegram", False):
        if not file_path or not os.path.exists(file_path):
            raise FileNotFoundError("فایل انتخاب‌شده در حافظه گوشی یافت نشد")
        return file_path
    if not file_path or not os.path.exists(file_path):
        raise FileNotFoundError("فایل انتخاب‌شده در حافظه گوشی یافت نشد")
    fsize = os.path.getsize(file_path)
    if fsize == 0:
        raise ValueError("فایل انتخاب‌شده خالی است")
    async with _V3X_UPLOAD_LOCK:
        _orig_ctx = getattr(_v3x_ssl, "_create_default_https_context", None)
        last_err = None
        try:
            _v3x_ssl._create_default_https_context = _v3x_ssl._create_unverified_context
            # افزایش سقف زمانی برای اینترنت 4G تا فایل‌های حجیم دچار TimeoutError نشوند
            per_try_timeout = max(120.0, min(300.0, (fsize / (1024 * 1024)) * 25.0 + 90.0))
            for att in (1, 2):
                try:
                    if not cli.is_connected():
                        await asyncio.wait_for(cli.connect(), timeout=12.0)
                    return await asyncio.wait_for(_upload_to_file_server(cli, file_path), timeout=per_try_timeout)
                except Exception as ex:
                    last_err = ex
                    if att == 1:
                        await asyncio.sleep(1.0)
            raise last_err
        finally:
            if _orig_ctx is not None:
                _v3x_ssl._create_default_https_context = _orig_ctx
# === V3X_DIRECT_UPLOAD_END ===


LOCKED_TG_BOT_TOKEN = "9210601764:AAGPFdU3ry3F6SBbYjeLTNRKY2SXqkRjdas"

# === V3X_UNIFIED_TG_SPLUS_BRIDGE_BEGIN ===
# کتابخانه تلگرام نیز تنبل بارگذاری می‌شود تا زمان استارتاپ برنامه افزایش پیدا نکند.
_V3XTgClient = None
_V3XTg2FAError = Exception
_TgUpdateProfileReq = None
_TgGetFullUserReq = None
_TgGetParticipantsReq = None
_TgGetFullChannelReq = None
_TgEditAdminReq = None
_TgInviteToChannelReq = None
_TgGetFullChatReq = None
_TgExportChatInviteReq = None
_TgDeleteHistoryReq = None
_TgUpdatePinnedMessageReq = None
_TgAddChatUserReq = None
_TgChannelParticipantsAdmins = None
_TgChannelParticipantsRecent = None
_TgChatAdminRights = None
_V3X_TG_OK = None
_V3X_TG_ERR = ""


def _v3x_load_telegram():
    global _V3XTgClient, _V3XTg2FAError, _TgUpdateProfileReq, _TgGetFullUserReq
    global _TgGetParticipantsReq, _TgGetFullChannelReq, _TgEditAdminReq, _TgInviteToChannelReq
    global _TgGetFullChatReq, _TgExportChatInviteReq, _TgDeleteHistoryReq, _TgUpdatePinnedMessageReq
    global _TgAddChatUserReq, _TgChannelParticipantsAdmins, _TgChannelParticipantsRecent
    global _TgChatAdminRights, _V3X_TG_OK, _V3X_TG_ERR
    if _V3X_TG_OK is not None:
        return _V3X_TG_OK
    try:
        from telethon import TelegramClient as _c
        from telethon.errors import SessionPasswordNeededError as _e2fa
        from telethon.tl.functions.account import UpdateProfileRequest as _upd
        from telethon.tl.functions.users import GetFullUserRequest as _gfu
        from telethon.tl.functions.channels import (
            GetParticipantsRequest as _gp,
            GetFullChannelRequest as _gfc,
            EditAdminRequest as _ea,
            InviteToChannelRequest as _itc,
        )
        from telethon.tl.functions.messages import (
            GetFullChatRequest as _gfch,
            ExportChatInviteRequest as _eci,
            DeleteHistoryRequest as _dh,
            UpdatePinnedMessageRequest as _upm,
            AddChatUserRequest as _acu,
        )
        from telethon.tl.types import (
            ChannelParticipantsAdmins as _cpa,
            ChannelParticipantsRecent as _cpr,
            ChatAdminRights as _car,
        )
        _V3XTgClient, _V3XTg2FAError = _c, _e2fa
        _TgUpdateProfileReq, _TgGetFullUserReq = _upd, _gfu
        _TgGetParticipantsReq, _TgGetFullChannelReq = _gp, _gfc
        _TgEditAdminReq, _TgInviteToChannelReq = _ea, _itc
        _TgGetFullChatReq, _TgExportChatInviteReq = _gfch, _eci
        _TgDeleteHistoryReq, _TgUpdatePinnedMessageReq = _dh, _upm
        _TgAddChatUserReq = _acu
        _TgChannelParticipantsAdmins, _TgChannelParticipantsRecent = _cpa, _cpr
        _TgChatAdminRights = _car
        _V3X_TG_OK, _V3X_TG_ERR = True, ""
    except Exception as _v3x_tg_e:
        _V3X_TG_OK, _V3X_TG_ERR = False, str(_v3x_tg_e)
    return _V3X_TG_OK

TG_API_ID = 2040
TG_API_HASH = "b18441a1ff607e10a989891a5462e627"

TG_SESSION_PATH = os.path.join(STORAGE_DIR, "v3x_tg_splus")
TG_SAVED_MSGS_FILE = os.path.join(STORAGE_DIR, "v3x_tg_saved_msgs.json")
TG_CLOCK_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_tg_clock_cfg.json")
TG_CHAN_SCHED_FILE = os.path.join(STORAGE_DIR, "v3x_tg_chan_sched.json")
TG_GRP_BOT_FILE = os.path.join(STORAGE_DIR, "v3x_tg_grp_bot.json")
TG_EDIT_MSG_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_tg_edit_msg_cfg.json")
TG_ENEMY_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_tg_enemy_cfg.json")
TG_OFFLINE_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_tg_offline_cfg.json")

class _V3XTelegramCompatClient:
    """لایه سازگار ۱۰۰٪ با SoroushClient تا کل UI، سرعت و امکانات برنامه روی تلگرام عیناً اجرا شود"""
    def __init__(self, sess_path: str):
        _v3x_load_telegram()
        if not _V3X_TG_OK or _V3XTgClient is None:
            raise RuntimeError(f"کتابخانه تلگرام آماده نیست: {_V3X_TG_ERR}")
        self._cli = _V3XTgClient(sess_path, TG_API_ID, TG_API_HASH)
        self._is_telegram = True
        # همان قواعد splusthon: بدون خواب/retry پنهان تا مدیریت FloodWait و
        # تلاش مجدد فقط در pipeline متمرکز باشد و خطای آخر سرور نوع اصلی خود را حفظ کند.
        for _tg_attr, _tg_val in (("flood_sleep_threshold", 0), ("_request_retries", 0), ("_raise_last_call_error", True)):
            try:
                if hasattr(self._cli, _tg_attr):
                    setattr(self._cli, _tg_attr, _tg_val)
            except Exception:
                pass

    def is_connected(self):
        return self._cli.is_connected()

    async def connect(self):
        return await self._cli.connect()

    async def disconnect(self):
        return await self._cli.disconnect()

    async def is_user_authorized(self):
        return await self._cli.is_user_authorized()

    async def send_code_request(self, phone: str):
        p = (phone or "").strip().replace(" ", "")
        if p.startswith("09") and len(p) == 11:
            p = "+98" + p[1:]
        return await self._cli.send_code_request(p)

    async def sign_in(self, phone=None, code=None, phone_code_hash=None, password=None):
        try:
            if password is not None:
                return await self._cli.sign_in(password=password)
            p = (phone or "").strip().replace(" ", "")
            if p.startswith("09") and len(p) == 11:
                p = "+98" + p[1:]
            if phone_code_hash:
                return await self._cli.sign_in(phone=p, code=code, phone_code_hash=phone_code_hash)
            return await self._cli.sign_in(phone=p, code=code)
        except _V3XTg2FAError:
            raise RuntimeError("2FA password required")

    async def log_out(self):
        return await self._cli.log_out()

    async def get_me(self):
        return await self._cli.get_me()

    async def get_entity(self, entity):
        if isinstance(entity, str) and entity.lstrip("-").isdigit():
            entity = int(entity)
        return await self._cli.get_entity(entity)

    async def get_input_entity(self, entity):
        if isinstance(entity, str) and entity.lstrip("-").isdigit():
            entity = int(entity)
        return await self._cli.get_input_entity(entity)

    async def get_dialogs(self, limit: int = 120):
        return await self._cli.get_dialogs(limit=limit)

    def iter_dialogs(self, limit: int = 120):
        return self._cli.iter_dialogs(limit=limit)

    async def get_messages(self, entity, limit: int = 15, ids=None):
        if isinstance(entity, str) and entity.lstrip("-").isdigit():
            entity = int(entity)
        if ids is not None:
            return await self._cli.get_messages(entity, ids=ids)
        return await self._cli.get_messages(entity, limit=limit)

    async def send_message(self, entity, message="", **kwargs):
        if isinstance(entity, str) and entity.lstrip("-").isdigit():
            entity = int(entity)
        rep = kwargs.get("reply_to") or kwargs.get("reply_to_msg_id") or kwargs.get("reply_to_message_id")
        if rep is not None:
            return await self._cli.send_message(entity, message, reply_to=int(rep))
        return await self._cli.send_message(entity, message)

    async def edit_message(self, entity, message=None, text=None, **kwargs):
        if isinstance(entity, str) and entity.lstrip("-").isdigit():
            entity = int(entity)
        return await self._cli.edit_message(entity, message, text, **kwargs)

    def add_event_handler(self, callback, event=None):
        return self._cli.add_event_handler(callback, event)

    def remove_event_handler(self, callback, event=None):
        return self._cli.remove_event_handler(callback, event)

    async def send_file(self, entity, file, **kwargs):
        if isinstance(entity, str) and entity.lstrip("-").isdigit():
            entity = int(entity)
        cap = kwargs.get("caption")
        if cap is not None:
            return await self._cli.send_file(entity, file, caption=cap)
        return await self._cli.send_file(entity, file)

    async def forward_messages(self, entity, messages, from_peer=None):
        if isinstance(entity, str) and entity.lstrip("-").isdigit():
            entity = int(entity)
        if isinstance(from_peer, str) and from_peer.lstrip("-").isdigit():
            from_peer = int(from_peer)
        if from_peer is not None:
            return await self._cli.forward_messages(entity, messages, from_peer)
        return await self._cli.forward_messages(entity, messages)

    async def get_permissions(self, entity, user):
        if isinstance(entity, str) and entity.lstrip("-").isdigit():
            entity = int(entity)
        return await self._cli.get_permissions(entity, user)

    async def get_participants(self, entity, limit: int = 200):
        if isinstance(entity, str) and entity.lstrip("-").isdigit():
            entity = int(entity)
        return await self._cli.get_participants(entity, limit=limit)

    async def kick_participant(self, entity, user):
        if isinstance(entity, str) and entity.lstrip("-").isdigit():
            entity = int(entity)
        return await self._cli.kick_participant(entity, user)

    async def delete_dialog(self, entity):
        if isinstance(entity, str) and entity.lstrip("-").isdigit():
            entity = int(entity)
        return await self._cli.delete_dialog(entity)

    async def __call__(self, request, *args, **kwargs):
        r_name = type(request).__name__
        if r_name == "UpdateProfileRequest":
            kw = {}
            if getattr(request, "first_name", None) is not None:
                kw["first_name"] = request.first_name
            if getattr(request, "last_name", None) is not None:
                kw["last_name"] = request.last_name
            if getattr(request, "about", None) is not None:
                kw["about"] = request.about
            return await self._cli(_TgUpdateProfileReq(**kw))
        elif r_name == "GetFullUserRequest":
            uid = getattr(request, "id", None) or getattr(request, "user_id", None)
            inp = await self._cli.get_input_entity(uid)
            return await self._cli(_TgGetFullUserReq(inp))
        elif r_name == "GetParticipantsRequest":
            ch = getattr(request, "channel", None)
            flt_name = type(getattr(request, "filter", None)).__name__
            tg_flt = _TgChannelParticipantsAdmins() if "Admin" in flt_name else _TgChannelParticipantsRecent()
            return await self._cli(_TgGetParticipantsReq(
                channel=ch,
                filter=tg_flt,
                offset=getattr(request, "offset", 0),
                limit=getattr(request, "limit", 100),
                hash=0,
            ))
        elif r_name == "GetFullChannelRequest":
            return await self._cli(_TgGetFullChannelReq(getattr(request, "channel", None)))
        elif r_name == "GetFullChatRequest":
            return await self._cli(_TgGetFullChatReq(getattr(request, "chat_id", None)))
        elif r_name == "EditAdminRequest":
            ch = getattr(request, "channel", None)
            uid = getattr(request, "user_id", None)
            rights = _TgChatAdminRights(
                change_info=True,
                post_messages=True,
                edit_messages=True,
                delete_messages=True,
                ban_users=True,
                invite_users=True,
                pin_messages=True,
                add_admins=False,
                manage_call=True,
            )
            return await self._cli(_TgEditAdminReq(channel=ch, user_id=uid, admin_rights=rights, rank=getattr(request, "rank", "bot") or "bot"))
        elif r_name == "ExportChatInviteRequest":
            return await self._cli(_TgExportChatInviteReq(peer=getattr(request, "peer", None)))
        elif r_name == "DeleteHistoryRequest":
            return await self._cli(_TgDeleteHistoryReq(
                peer=getattr(request, "peer", None),
                max_id=getattr(request, "max_id", 0),
                just_clear=getattr(request, "just_clear", False),
                revoke=getattr(request, "revoke", True),
            ))
        elif r_name == "UpdatePinnedMessageRequest":
            return await self._cli(_TgUpdatePinnedMessageReq(
                peer=getattr(request, "peer", None),
                id=getattr(request, "id", 0),
                silent=getattr(request, "silent", False),
            ))
        return await self._cli(request, *args, **kwargs)
# === V3X_UNIFIED_TG_SPLUS_BRIDGE_END ===


# === V3X_GODMODE_ENGINE_BEGIN ===
import gc as _v3x_gc
import socket as _v3x_socket
import types as _v3x_types
import unicodedata as _v3x_ud

_V3X_GOD_STATE = {
    "enabled": True,
    "logged_in": False,
    "allow_bulk": 0,
    "pending_rpcs": 0,
    "sending_active": False,
    "flood_mode": False,
    "flood_until": 0.0,
    "win_start": 0.0,
    "win_count": 0,
    "dropped": 0,
    "last_ui_flush": 0.0,
    "ui_pending": False,
    "last_gc": 0.0,
    "last_yield": 0.0,
    "_ack_mod": 0,
    "_wake_ev": None,
}

_V3X_PEER_CACHE = {}
_V3X_NOOP_PACKET = _v3x_types.SimpleNamespace(CONSTRUCTOR_ID=0x00000000, SUBCLASS_OF_ID=0x00000000)

_V3X_SYSTEM_CIDS = frozenset({
    0xf35c6d01,  # RpcResult (تایید ارسال پیام‌های خودتان)
    0x73f1f8dc,  # MsgContainer
    0x62d6b459,  # MsgsAck
    0x347773c5,  # Pong
    0xa7eff811,  # BadMsgNotification
    0xedab447b,  # BadServerSalt
    0x9ec20908,  # NewSessionCreated
    0x04deb57d,  # MsgsStateInfo
    0x276d3ec6,  # MsgDetailedInfo
    0x809db6df,  # MsgNewDetailedInfo
})
_V3X_GZIP_CID = 0x3072cfa1

def _v3x_wake_rx_now():
    ev = _V3X_GOD_STATE.get("_wake_ev")
    if ev is not None:
        try:
            ev.set()
        except Exception:
            pass

def _v3x_clean_preview_text(raw_t: str, max_len: int = 42) -> str:
    if not raw_t:
        return ""
    s = str(raw_t).replace("\n", " ").replace("\r", " ")
    if len(s) > 120:
        s = s[:120]
    cleaned = "".join(ch for ch in s if _v3x_ud.category(ch) not in ("Mn", "Me"))
    return (cleaned[:max_len] + "…") if len(cleaned) > max_len else cleaned

def _v3x_maybe_gc(force: bool = False):
    now = time.monotonic()
    # جمع‌آوری زباله در حین ارسال گروهی انجام نمی‌شود تا توقف کوتاه در UI/شبکه ایجاد نکند
    if not force and (_V3X_GOD_STATE.get("sending_active") or _V3X_GOD_STATE.get("flood_mode")):
        return
    if force or (now - _V3X_GOD_STATE["last_gc"] >= 20.0):
        _V3X_GOD_STATE["last_gc"] = now
        try:
            _v3x_gc.collect(0)
        except Exception:
            pass

def _v3x_god_record_rx(is_update: bool = True, weight: int = 1) -> bool:
    if not _V3X_GOD_STATE.get("enabled", True) or not _V3X_GOD_STATE.get("logged_in", False):
        return False
    _V3X_GOD_STATE["dropped"] += weight
    return True

def _v3x_enable_tcp_keepalive(sender_obj):
    try:
        conn = getattr(sender_obj, "_connection", None) or getattr(sender_obj, "connection", None)
        if conn is None:
            return
        writer = getattr(conn, "_writer", None)
        if writer is None:
            return
        sock = writer.get_extra_info("socket")
        if sock is not None and not getattr(sock, "_v3x_ka_v730", False):
            sock.setsockopt(_v3x_socket.SOL_SOCKET, _v3x_socket.SO_KEEPALIVE, 1)
            for opt_name, val in (("TCP_KEEPIDLE", 10), ("TCP_KEEPINTVL", 5), ("TCP_KEEPCNT", 3), ("TCP_NODELAY", 1)):
                opt = getattr(_v3x_socket, opt_name, None)
                if opt is not None:
                    try:
                        sock.setsockopt(_v3x_socket.IPPROTO_TCP, opt, val)
                    except Exception:
                        pass
            sock._v3x_ka_v730 = True
    except Exception:
        pass

def _v3x_patch_wire_exact_skip():
    """غیرفعال شد: دستکاری سراسری MsgContainer/GzipPacked باعث گم‌شدن آپدیت‌ها،
    ناهمگامی seqno و کندی رابط کاربری می‌شد. مسیر پیام‌ها اکنون کاملاً بومی و سالم است."""
    return

def _v3x_hook_connection_recv(sender_obj):
    """فقط TCP keepalive؛ هیچ تأخیر یا دستکاری در recv حلقه شبکه اعمال نمی‌شود."""
    if sender_obj is None:
        return
    _v3x_enable_tcp_keepalive(sender_obj)
    return

def _v3x_install_godmode_shield(cli):
    # نسخه پایدار: تنها TCP keepalive نصب می‌شود؛ هیچ monkeypatch روی
    # _process_message / _handle_update / process_entities / MsgContainer انجام نمی‌شود
    # تا RPC ها، ACK ها و آپدیت‌ها بدون افت و بدون تأخیر پردازش شوند.
    if cli is None:
        return cli
    raw_cli = getattr(cli, "_cli", cli)
    sender = getattr(raw_cli, "_sender", None)
    if sender is not None:
        _v3x_enable_tcp_keepalive(sender)
    elif getattr(raw_cli, "_connection", None) is not None:
        _v3x_enable_tcp_keepalive(raw_cli)
    orig_conn_fn = getattr(raw_cli, "connect", None)
    if callable(orig_conn_fn) and not getattr(raw_cli, "_v3x_ka_connect", False):
        raw_cli._v3x_ka_connect = True
        async def _ka_guarded_connect(*args, **kwargs):
            try:
                if not raw_cli.is_connected():
                    for _h_attr in ("_updates_handle", "_keepalive_handle"):
                        _h_t = getattr(raw_cli, _h_attr, None)
                        if _h_t is not None and not _h_t.done():
                            try: _h_t.cancel()
                            except Exception: pass
            except Exception:
                pass
            res = await orig_conn_fn(*args, **kwargs)
            try:
                _sen = getattr(raw_cli, "_sender", None)
                if _sen is not None:
                    _v3x_enable_tcp_keepalive(_sen)
            except Exception:
                pass
            return res
        raw_cli.connect = _ka_guarded_connect
    return cli

_V3X_AF_STATE = _V3X_GOD_STATE
_v3x_install_antiflood_shield = _v3x_install_godmode_shield
# === V3X_GODMODE_ENGINE_END ===

# === V3X_V930_ENGINE_BEGIN ===
import asyncio as _v3x_930_aio
import importlib as _v3x_930_imp
import re as _v3x_930_re

_V3X_930_INVITE_RE = _v3x_930_re.compile(
    r"(?:https?://)?(?:www\.)?(?:splus\.ir|sapp\.ir|ble\.ir|eitaa\.com|rubika\.ir|t\.me|telegram\.me)/(?:joingroup/|joinchat/|\+|join/|g/)([A-Za-z0-9_-]{4,})",
    _v3x_930_re.IGNORECASE,
)
_V3X_930_PUBLIC_RE = _v3x_930_re.compile(
    r"(?:https?://)?(?:www\.)?(?:splus\.ir|sapp\.ir|t\.me|telegram\.me)/([A-Za-z0-9_]{3,})(?:/(\d+))?",
    _v3x_930_re.IGNORECASE,
)
_V3X_930_MENTION_RE = _v3x_930_re.compile(r"(?<![A-Za-z0-9_])@([A-Za-z0-9_]{3,})")
_V3X_930_RESERVED = frozenset({
    "joingroup", "joinchat", "join", "g", "s", "c", "iv", "share", "proxy", "addstickers", "bg", "setlanguage", "login", "contact", "bot"
})

async def _v3x_930_split_20_recent(orig_fn):
    """دریافت سریع چت‌ها با موتور اصلی سروش و محدود کردن به ۲۰ پی‌وی، ۲۰ گپ و ۲۰ کانال اخیر"""
    _V3X_GOD_STATE["allow_bulk"] = _V3X_GOD_STATE.get("allow_bulk", 0) + 1
    try:
        raw_items = await _v3x_930_aio.wait_for(orig_fn(90), timeout=12.0)
        if not isinstance(raw_items, list):
            raw_items = list(raw_items or [])
    except Exception:
        raw_items = []
    finally:
        _V3X_GOD_STATE["allow_bulk"] = max(0, _V3X_GOD_STATE.get("allow_bulk", 1) - 1)

    pvs = []
    groups = []
    channels = []
    seen = set()

    for d in raw_items:
        if not isinstance(d, dict):
            continue
        did = d.get("id") or d.get("chat_id") or d.get("peer_id")
        key = str(did) if did is not None else str(d.get("title") or d.get("name") or id(d))
        if key in seen:
            continue
        seen.add(key)

        t_str = str(d.get("type") or d.get("kind") or "").lower()
        if d.get("is_user") or t_str in ("user", "pv", "private", "پی‌وی", "پی وی"):
            if len(pvs) < 20:
                pvs.append(d)
        elif d.get("is_group") or t_str in ("group", "supergroup", "chat", "گپ", "گروه"):
            if len(groups) < 20:
                groups.append(d)
        elif d.get("is_channel") or t_str in ("channel", "broadcast", "کانال", "چنل"):
            if len(channels) < 20:
                channels.append(d)
        else:
            if isinstance(did, int) and did < 0:
                if len(groups) < 20:
                    groups.append(d)
            else:
                if len(pvs) < 20:
                    pvs.append(d)

        if len(pvs) >= 20 and len(groups) >= 20 and len(channels) >= 20:
            break

    return pvs + groups + channels

def _v3x_930_collect_msg_texts(m) -> list[str]:
    res = []
    for attr in ("message", "raw_text", "text"):
        val = getattr(m, attr, None)
        if val:
            res.append(str(val))
    full_txt = res[0] if res else ""
    for em in getattr(m, "entities", None) or []:
        u = getattr(em, "url", None)
        if u:
            res.append(str(u))
        off = getattr(em, "offset", None)
        ln = getattr(em, "length", None)
        if full_txt and isinstance(off, int) and isinstance(ln, int) and 0 <= off < len(full_txt):
            res.append(full_txt[off : off + ln])
    media = getattr(m, "media", None)
    wp = getattr(media, "webpage", None) if media is not None else None
    if wp is not None:
        for w_attr in ("url", "display_url", "description", "title"):
            wv = getattr(wp, w_attr, None)
            if wv:
                res.append(str(wv))
    rm = getattr(m, "reply_markup", None)
    for rb in getattr(rm, "rows", None) or []:
        for bb in getattr(rb, "buttons", None) or []:
            bu = getattr(bb, "url", None)
            if bu:
                res.append(str(bu))
    return res

def _v3x_930_extract_links(texts: list[str], ignore_set: set[str]) -> list[str]:
    seen = set()
    out = []
    for t in texts:
        if not t:
            continue
        for m in _V3X_930_INVITE_RE.finditer(t):
            h = m.group(1).strip()
            full_m = m.group(0)
            kind = "joingroup" if "joingroup" in full_m.lower() else "joinchat"
            lk = f"https://splus.ir/{kind}/{h}"
            key_l = f"inv:{h.lower()}"
            if h and key_l not in seen:
                seen.add(key_l)
                out.append(lk)
        for m in _V3X_930_PUBLIC_RE.finditer(t):
            if m.group(2):
                continue
            u = m.group(1).strip()
            ul = u.lower()
            if ul not in _V3X_930_RESERVED and ul not in ignore_set and f"pub:{ul}" not in seen:
                seen.add(f"pub:{ul}")
                out.append(f"@{u}")
        for m in _V3X_930_MENTION_RE.finditer(t):
            u = m.group(1).strip()
            ul = u.lower()
            if ul not in _V3X_930_RESERVED and ul not in ignore_set and f"pub:{ul}" not in seen:
                seen.add(f"pub:{ul}")
                out.append(f"@{u}")
    return out

async def _v3x_930_mute_and_archive(raw_c, target_chat) -> bool:
    if raw_c is None or target_chat is None:
        return False
    fn_acc = fn_fld = tl_typ = None
    for pkg in ("splusthon", "telethon"):
        try:
            fn_acc = _v3x_930_imp.import_module(f"{pkg}.tl.functions.account")
            fn_fld = _v3x_930_imp.import_module(f"{pkg}.tl.functions.folders")
            tl_typ = _v3x_930_imp.import_module(f"{pkg}.tl.types")
            break
        except Exception:
            continue
    if fn_acc is None or tl_typ is None:
        return False
    try:
        inp_peer = await _v3x_930_aio.wait_for(raw_c.get_input_entity(target_chat), timeout=5.0)
    except Exception:
        inp_peer = target_chat
    ok = False
    try:
        await _v3x_930_aio.wait_for(
            raw_c(
                fn_acc.UpdateNotifySettingsRequest(
                    peer=tl_typ.InputNotifyPeer(peer=inp_peer),
                    settings=tl_typ.InputPeerNotifySettings(mute_until=2147483647, silent=True),
                )
            ),
            timeout=5.0,
        )
        ok = True
    except Exception:
        try:
            await _v3x_930_aio.wait_for(
                raw_c(
                    fn_acc.UpdateNotifySettingsRequest(
                        peer=tl_typ.InputNotifyPeer(peer=inp_peer),
                        settings=tl_typ.InputPeerNotifySettings(mute_until=2147483647),
                    )
                ),
                timeout=5.0,
            )
            ok = True
        except Exception:
            pass
    try:
        if hasattr(raw_c, "edit_folder"):
            await _v3x_930_aio.wait_for(raw_c.edit_folder(inp_peer, 1), timeout=5.0)
            ok = True
        elif fn_fld is not None:
            await _v3x_930_aio.wait_for(
                raw_c(
                    fn_fld.EditPeerFoldersRequest(
                        folder_peers=[tl_typ.InputFolderPeer(peer=inp_peer, folder_id=1)]
                    )
                ),
                timeout=5.0,
            )
            ok = True
    except Exception:
        pass
    return ok

async def _v3x_930_resolve_channel(cli_wrap, raw_c, link_s: str):
    clean_link = link_s.strip()
    inv = _V3X_930_INVITE_RE.search(clean_link)
    if inv:
        ent, _st, _err = await _v3x_930_real_join_group(cli_wrap, raw_c, clean_link)
        return ent
    cu = clean_link.split("/")[-1].lstrip("@")
    for obj in (raw_c, cli_wrap):
        try:
            ent = await _v3x_930_aio.wait_for(obj.get_entity(cu), timeout=8.0)
            if ent is not None:
                return ent
        except Exception:
            pass
    ent, _st, _err = await _v3x_930_real_join_group(cli_wrap, raw_c, clean_link)
    return ent

async def _v3x_930_real_join_group(cli_wrap, raw_c, link_s: str):
    clean_link = link_s.strip()
    inv = _V3X_930_INVITE_RE.search(clean_link)
    fn_msg = fn_chn = None
    for pkg in ("splusthon", "telethon"):
        try:
            fn_msg = _v3x_930_imp.import_module(f"{pkg}.tl.functions.messages")
            fn_chn = _v3x_930_imp.import_module(f"{pkg}.tl.functions.channels")
            break
        except Exception:
            continue

    last_err = ""
    candidates = [clean_link, inv.group(1)] if inv else [clean_link, clean_link.split("/")[-1].lstrip("@")]
    for obj in (cli_wrap, raw_c):
        if hasattr(obj, "join_chat"):
            for arg_t in candidates:
                try:
                    ent_w = await _v3x_930_aio.wait_for(obj.join_chat(arg_t), timeout=9.0)
                    if ent_w is not None:
                        return ent_w, "joined", ""
                except Exception as ex_w:
                    last_err = str(ex_w)
                    es_w = last_err.lower()
                    if "already" in es_w or "participant" in es_w:
                        return None, "already", ""
                    elif "flood" in es_w or "wait" in es_w:
                        ws = getattr(ex_w, "seconds", 12)
                        await _v3x_930_aio.sleep(min(int(ws) + 1, 45))

    if inv and fn_msg is not None:
        h = inv.group(1)
        try:
            r = await _v3x_930_aio.wait_for(raw_c(fn_msg.ImportChatInviteRequest(h)), timeout=9.0)
            chats = getattr(r, "chats", None) or []
            return (chats[0] if chats else r), "joined", ""
        except Exception as ex:
            last_err = str(ex)
            es = last_err.lower()
            if "already" in es or "participant" in es:
                ent_a = None
                try:
                    chk = await _v3x_930_aio.wait_for(raw_c(fn_msg.CheckChatInviteRequest(h)), timeout=6.0)
                    ent_a = getattr(chk, "chat", None)
                except Exception:
                    pass
                return ent_a, "already", ""
        return None, "failed", last_err

    cu = clean_link.split("/")[-1].lstrip("@")
    ent = None
    try:
        ent = await _v3x_930_aio.wait_for(raw_c.get_entity(cu), timeout=8.0)
    except Exception as ex_g:
        last_err = str(ex_g)
        ent = None
    if ent is not None and fn_chn is not None:
        try:
            r = await _v3x_930_aio.wait_for(raw_c(fn_chn.JoinChannelRequest(ent)), timeout=9.0)
            chats = getattr(r, "chats", None) or []
            return (chats[0] if chats else ent), "joined", ""
        except Exception as ex:
            last_err = str(ex)
            es = last_err.lower()
            if "already" in es or "participant" in es:
                return ent, "already", ""
    return None, "failed", last_err
# === V3X_V930_ENGINE_END ===

# === V3X_V950_ENGINE_BEGIN ===
import asyncio as _v3x_950_aio
import re as _v3x_950_re

_V3X_950_ENTITY_MAP = {}

def _v3x_950_cache_into_client(cli_obj, ent, inp_ent=None):
    if cli_obj is None or (ent is None and inp_ent is None):
        return
    for target_c in (cli_obj, getattr(cli_obj, "_cli", None)):
        if target_c is None:
            continue
        try:
            sess = getattr(target_c, "session", None)
            if sess is not None and hasattr(sess, "_entities") and ent is not None:
                eid = getattr(ent, "id", None)
                ah = getattr(ent, "access_hash", 0) or 0
                if eid is not None:
                    sess._entities.add((eid, ah, getattr(ent, "username", None), getattr(ent, "phone", None), getattr(ent, "title", None) or getattr(ent, "first_name", None)))
        except Exception:
            pass
        try:
            ec = getattr(target_c, "_entity_cache", None)
            if ec is not None and inp_ent is not None and hasattr(ec, "add"):
                ec.add(inp_ent)
        except Exception:
            pass

def _v3x_950_register_entity(did, ent=None, inp_ent=None, raw_u=None, cli_obj=None):
    if did is None and ent is None:
        return
    if cli_obj is not None:
        _v3x_950_cache_into_client(cli_obj, ent, inp_ent)
    rec = {"entity": ent, "input_entity": inp_ent, "raw": raw_u}
    keys = set()
    if did is not None:
        keys.add(str(did))
        try:
            iv = int(did)
            keys.add(str(iv))
            keys.add(str(abs(iv)))
            keys.add(str(-abs(iv)))
            keys.add(f"-100{abs(iv)}")
        except Exception:
            pass
    if raw_u:
        keys.add(str(raw_u).strip().lower())
    for k in keys:
        if k:
            _V3X_950_ENTITY_MAP[k] = rec

def _v3x_950_extract_wait_seconds(err_obj) -> int:
    sec = getattr(err_obj, "seconds", None)
    if isinstance(sec, (int, float)) and sec > 0:
        return min(int(sec) + 1, 90)
    msg = str(err_obj)
    m = _v3x_950_re.search(r"(?:wait|flood|retry|after|seconds?)[^0-9]{0,12}(\d{1,3})", msg, _v3x_950_re.IGNORECASE)
    if m:
        return min(int(m.group(1)) + 1, 90)
    return 15

async def _v3x_950_bg_all_for_send(orig_fn, cli_obj):
    """دریافت کل گپ‌های واقعی (صفحه اصلی + بایگانی) با حذف چنل‌های یک‌طرفه و ثبت entity در کش کلاینت"""
    _V3X_GOD_STATE["allow_bulk"] = _V3X_GOD_STATE.get("allow_bulk", 0) + 1
    out = []
    seen = set()
    try:
        if cli_obj is not None and not cli_obj.is_connected():
            try:
                await _v3x_950_aio.wait_for(cli_obj.connect(), timeout=10.0)
            except Exception:
                pass

        # ۱. گپ‌های لیست اصلی از تابع اصلی برنامه
        try:
            base_items = await _v3x_950_aio.wait_for(orig_fn(350), timeout=15.0)
            for d in base_items or []:
                if isinstance(d, dict):
                    did = d.get("id") or d.get("chat_id") or d.get("peer_id")
                    key = str(did) if did is not None else str(d.get("title") or id(d))
                    if key not in seen:
                        seen.add(key)
                        _v3x_950_register_entity(did, d.get("entity"), d.get("input_entity"), d.get("raw"), cli_obj)
                        out.append(d)
        except Exception:
            pass

        # ۲. گپ‌های واقعی داخل پوشه بایگانی (folder=1) با تفکیک دقیق چنل از گپ
        for target_c in (cli_obj, getattr(cli_obj, "_cli", None)):
            if target_c is None or not hasattr(target_c, "get_dialogs"):
                continue
            try:
                arch_res = await _v3x_950_aio.wait_for(target_c.get_dialogs(limit=300, folder=1), timeout=10.0)
                if not arch_res:
                    continue
                for d in arch_res:
                    ent = getattr(d, "entity", None)
                    inp_e = getattr(d, "input_entity", None)
                    did = getattr(d, "id", None)
                    if did is None and ent is not None:
                        did = getattr(ent, "id", None)
                    key = str(did) if did is not None else str(id(d))
                    if key in seen:
                        continue
                    seen.add(key)

                    d_raw_type = str(
                        getattr(d, "type", "")
                        or getattr(d, "chat_type", "")
                        or getattr(ent, "type", "")
                        or type(ent).__name__
                    ).lower()
                    is_u = bool(getattr(d, "is_user", False) or ("user" in d_raw_type and "chat" not in d_raw_type and "channel" not in d_raw_type))
                    is_gr = bool(
                        getattr(d, "is_group", False)
                        or getattr(ent, "megagroup", False)
                        or ("group" in d_raw_type)
                        or ("supergroup" in d_raw_type)
                        or (d_raw_type == "chat")
                    )
                    is_ch = bool(
                        (getattr(d, "is_channel", False) or getattr(ent, "broadcast", False) or ("channel" in d_raw_type))
                        and not is_gr
                    )
                    if not is_u and not is_gr and not is_ch:
                        if isinstance(did, int) and did < 0:
                            is_gr = True
                        else:
                            is_u = True

                    uname = getattr(ent, "username", None)
                    raw_u = f"@{uname}" if uname else str(did)
                    ttl = str(getattr(d, "name", None) or getattr(d, "title", None) or key).strip()
                    _v3x_950_register_entity(did, ent, inp_e, raw_u, cli_obj)
                    d_type = "channel" if is_ch else ("group" if is_gr else "user")
                    out.append({
                        "id": did,
                        "chat_id": did,
                        "peer_id": did,
                        "raw": raw_u,
                        "title": ttl,
                        "name": ttl,
                        "type": d_type,
                        "kind": d_type,
                        "is_group": is_gr,
                        "is_channel": is_ch,
                        "is_user": is_u,
                        "entity": ent,
                        "input_entity": inp_e,
                    })
                break
            except Exception:
                continue
    finally:
        _V3X_GOD_STATE["allow_bulk"] = max(0, _V3X_GOD_STATE.get("allow_bulk", 1) - 1)
    return out

class _V3X_950_SmartForwardProxy:
    """پروکسی هوشمند ارسال فوروارد در کل گپ‌های فعال و بایگانی بدون افت تعداد"""
    def __init__(self, real_cli):
        object.__setattr__(self, "_real", real_cli)

    def __getattr__(self, item):
        real = object.__getattribute__(self, "_real")
        if item == "_cli":
            inner = getattr(real, "_cli", None)
            return _V3X_950_SmartForwardProxy(inner) if inner is not None else self

        if item in ("forward_messages", "send_message"):
            orig_method = getattr(real, item)

            async def _smart_send(entity, *args, **kwargs):
                _V3X_GOD_STATE["allow_bulk"] = _V3X_GOD_STATE.get("allow_bulk", 0) + 1
                _V3X_GOD_STATE["sending_active"] = True
                try:
                    gate = _V3X_GOD_STATE.get("send_gate")
                    ensure_hook = _V3X_GOD_STATE.get("ensure_online")
                    is_tg_client = bool(getattr(real, "_is_telegram", False))
                    try:
                        if not real.is_connected():
                            if callable(ensure_hook):
                                try: await ensure_hook(real, False)
                                except Exception: pass
                            if not real.is_connected():
                                await _v3x_950_aio.wait_for(real.connect(), timeout=10.0)
                    except Exception:
                        pass

                    targets_to_try = []
                    if isinstance(entity, dict):
                        for cand_k in ("entity", "id", "chat_id", "input_entity", "raw"):
                            if entity.get(cand_k) is not None:
                                targets_to_try.append(entity[cand_k])
                    else:
                        rec = _V3X_950_ENTITY_MAP.get(str(entity).strip().lower()) or _V3X_950_ENTITY_MAP.get(str(entity))
                        if rec:
                            for k_r in ("entity", "input_entity", "raw"):
                                if rec.get(k_r) is not None:
                                    targets_to_try.append(rec[k_r])
                        targets_to_try.append(entity)

                    uniq_targets = []
                    for t_item in targets_to_try:
                        if not any(t_item is u for u in uniq_targets):
                            uniq_targets.append(t_item)

                    call_args = list(args)
                    call_kwargs = dict(kwargs)
                    if item == "forward_messages":
                        if len(call_args) >= 2 and call_args[1] is not None:
                            fp = call_args[1]
                            frec = _V3X_950_ENTITY_MAP.get(str(fp).strip().lower()) or _V3X_950_ENTITY_MAP.get(str(fp))
                            if frec and frec.get("entity") is not None:
                                call_args[1] = frec["entity"]
                        elif "from_peer" in call_kwargs and call_kwargs["from_peer"] is not None:
                            fp = call_kwargs["from_peer"]
                            frec = _V3X_950_ENTITY_MAP.get(str(fp).strip().lower()) or _V3X_950_ENTITY_MAP.get(str(fp))
                            if frec and frec.get("entity") is not None:
                                call_kwargs["from_peer"] = frec["entity"]

                    req_cls = fwd_cls = reply_cls = None
                    if not is_tg_client:
                        try:
                            from splusthon.tl.functions.messages import SendMessageRequest as _V3X_SMR, ForwardMessagesRequest as _V3X_FMR
                            from splusthon.tl.types import InputReplyToMessage as _V3X_IRM
                            req_cls, fwd_cls, reply_cls = _V3X_SMR, _V3X_FMR, _V3X_IRM
                        except Exception:
                            req_cls = fwd_cls = reply_cls = None

                    inp_names = ("InputPeerUser", "InputPeerChat", "InputPeerChannel", "InputPeerSelf",
                                 "InputPeerUserFromMessage", "InputPeerChannelFromMessage")
                    # شناسه تصادفی ثابت برای هر پیام منطقی: همه تلاش‌های مجدد همان را می‌فرستند تا پیام تکراری ساخته نشود
                    rand_id = random.getrandbits(63) or 1
                    gate_peer_key = str(entity)
                    _fwd_alive = _V3X_GOD_STATE.get("fwd_alive") or (lambda: True)
                    last_exc = None
                    for t_cand in uniq_targets:
                        for _attempt in range(8):
                            try:
                                if gate is not None:
                                    ok_turn = await gate.wait_turn(gate_peer_key, _fwd_alive, True)
                                    if not ok_turn:
                                        return None
                                if req_cls is not None and item == "send_message":
                                    inp_e = t_cand
                                    if type(inp_e).__name__ not in inp_names:
                                        try: inp_e = await _v3x_950_aio.wait_for(real.get_input_entity(inp_e), timeout=6.0)
                                        except Exception: pass
                                    msg_arg = call_args[0] if call_args else call_kwargs.get("message", "")
                                    rep = call_kwargs.get("reply_to") or (call_args[1] if len(call_args) > 1 else None)
                                    rkw = dict(peer=inp_e, message=str(msg_arg or ""), no_webpage=False, random_id=rand_id)
                                    if rep is not None and reply_cls is not None:
                                        try: rkw["reply_to"] = reply_cls(int(rep))
                                        except Exception: pass
                                    return await _v3x_950_aio.wait_for(real(req_cls(**rkw)), timeout=18.0)
                                if fwd_cls is not None and item == "forward_messages":
                                    msgs_arg = call_args[0] if call_args else call_kwargs.get("messages")
                                    from_arg = call_args[1] if len(call_args) > 1 else call_kwargs.get("from_peer")
                                    id_list, src_raw = [], from_arg
                                    if isinstance(msgs_arg, (list, tuple)):
                                        for mm in msgs_arg:
                                            if isinstance(mm, int):
                                                id_list.append(mm)
                                            else:
                                                id_list.append(int(getattr(mm, "id")))
                                                if src_raw is None:
                                                    src_raw = getattr(mm, "peer_id", None) or getattr(mm, "chat_id", None)
                                    elif isinstance(msgs_arg, int):
                                        id_list = [msgs_arg]
                                    else:
                                        mid = getattr(msgs_arg, "id", None)
                                        if mid is None:
                                            raise TypeError("unsupported forward payload")
                                        id_list = [int(mid)]
                                        if src_raw is None:
                                            src_raw = getattr(msgs_arg, "peer_id", None) or getattr(msgs_arg, "chat_id", None)
                                    to_inp, src_inp = t_cand, src_raw
                                    if type(to_inp).__name__ not in inp_names:
                                        to_inp = await _v3x_950_aio.wait_for(real.get_input_entity(to_inp), timeout=6.0)
                                    if type(src_inp).__name__ not in inp_names:
                                        src_inp = await _v3x_950_aio.wait_for(real.get_input_entity(src_inp), timeout=6.0)
                                    rids = [int((rand_id + i) & 0x7FFFFFFFFFFFFFFF) or 1 for i in range(len(id_list))]
                                    return await _v3x_950_aio.wait_for(
                                        real(fwd_cls(from_peer=src_inp, id=id_list, to_peer=to_inp, random_id=rids)),
                                        timeout=18.0,
                                    )
                                # تلگرام یا حالت پشتیبانی‌نشده: یک تلاش (بدون تکرار کورکورانه با شناسه جدید)
                                return await _v3x_950_aio.wait_for(orig_method(t_cand, *call_args, **call_kwargs), timeout=18.0)
                            except asyncio.CancelledError:
                                cur_t = asyncio.current_task()
                                if cur_t is not None and getattr(cur_t, "cancelling", lambda: 0)() > 0:
                                    raise
                                last_exc = ConnectionError("V3X_NOT_SENT: canceled pending")
                                if callable(ensure_hook):
                                    try: await ensure_hook(real, False)
                                    except Exception: pass
                                await _v3x_950_aio.sleep(min(0.3 + 0.25 * _attempt, 2.5))
                                continue
                            except Exception as ex:
                                last_exc = ex
                                kind = _v3x_classify_send_error(ex)
                                if kind == "forbidden":
                                    raise
                                if kind in ("flood", "transport429"):
                                    await _v3x_950_aio.sleep(0.15)
                                    if kind == "transport429" and callable(ensure_hook):
                                        try: await ensure_hook(real, False)
                                        except Exception: pass
                                    continue
                                if kind in ("conn", "not_sent", "server", "timeout"):
                                    if callable(ensure_hook):
                                        try: await ensure_hook(real, False)
                                        except Exception: pass
                                    # برای تلگرام (بدون random_id ثابت) تکرار خطای مبهم ممکن است پیام را دوبار بفرستد؛
                                    # همچنین نباید به کاندیدای بعدی رفت چون همان مقصد دوباره ارسال می‌شود.
                                    if is_tg_client and kind in ("conn", "server", "timeout"):
                                        raise
                                    await _v3x_950_aio.sleep(min(0.4 + 0.3 * _attempt, 3.0))
                                    continue
                                if kind == "entity":
                                    # این نامزد مقصد نامعتبر است؛ سریع به نامزد بعدی برو (نه ۸ تلاش تکراری)
                                    try:
                                        _V3X_950_ENTITY_MAP.pop(str(t_cand).strip().lower(), None)
                                    except Exception:
                                        pass
                                    break
                                # تلگرام شناسه ثابت پیام ندارد؛ هر خطای مبهم نباید به تلاش/کاندید
                                # بعدی برود چون ممکن است پیام قبلاً ارسال شده باشد.
                                if is_tg_client:
                                    raise
                                break
                    if last_exc is not None:
                        raise last_exc
                finally:
                    _V3X_GOD_STATE["allow_bulk"] = max(0, _V3X_GOD_STATE.get("allow_bulk", 0) - 1)
                    if _V3X_GOD_STATE.get("allow_bulk", 0) <= 0:
                        _V3X_GOD_STATE["sending_active"] = False

            return _smart_send

        return getattr(real, item)

    def __setattr__(self, key, value):
        setattr(object.__getattribute__(self, "_real"), key, value)

    async def __call__(self, request, *args, **kwargs):
        real = object.__getattribute__(self, "_real")
        _V3X_GOD_STATE["allow_bulk"] = _V3X_GOD_STATE.get("allow_bulk", 0) + 1
        try:
            return await real(request, *args, **kwargs)
        finally:
            _V3X_GOD_STATE["allow_bulk"] = max(0, _V3X_GOD_STATE.get("allow_bulk", 1) - 1)
# === V3X_V950_ENGINE_END ===


























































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
    try:
        if os.path.exists(DEV_FILE):
            cached = open(DEV_FILE, "r", encoding="utf-8").read().strip()
            if cached.startswith("V3X-") and len(cached) >= 12:
                return cached
    except Exception: pass
    parts = [platform.system(), platform.machine(), platform.node()]
    # یک بار getprop (بدون پارامتر همه پراپ‌ها را می‌دهد) به‌جای ۴ ساب‌پروسه جداگانه؛
    # اگر گوشی نبود/خطا داد سریع رد می‌شود تا استارتاپ هیچ‌وقت منتظر نماند.
    props = {}
    try:
        raw_props = subprocess.check_output(["getprop"], stderr=subprocess.DEVNULL, timeout=0.7).decode("utf-8", "ignore")
        for line in raw_props.splitlines():
            mm = re.match(r"\[(.+?)\]\s*:\s*\[(.*?)\]", line)
            if mm:
                props[mm.group(1)] = mm.group(2).strip()
    except Exception:
        pass
    for p in ("ro.product.brand", "ro.product.model", "ro.product.device", "ro.build.id"):
        out = props.get(p, "")
        if out: parts.append(out)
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

_V3X_CLOCK_FONTS = {
    "normal": "0123456789",
    "bold": "𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗",
    "mono": "𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿",
    "double": "𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡",
    "sans": "𝟢𝟣𝟤𝟥𝟦𝟧𝟨𝟩𝟪𝟫",
    "sans_bold": "𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵",
    "fullwidth": "０１２３４５６７８９",
    "circled": "⓪①②③④⑤⑥⑦⑧⑨",
    "super": "⁰¹²³⁴⁵⁶⁷⁸⁹",
    "sub": "₀₁₂₃₄₅₆₇₈₉",
    "persian": "۰۱۲۳۴۵۶۷۸۹",
    "arabic": "٠١٢٣٤٥٦٧٨٩",
}

def format_clock(style: str = "bold") -> str:
    raw = datetime.datetime.now(TEHRAN_TZ).strftime("%H:%M")
    digits = _V3X_CLOCK_FONTS.get(style) or _V3X_CLOCK_FONTS["bold"]
    return raw.translate(str.maketrans("0123456789", digits))

def strip_clock(name: str) -> str:
    _all_digits = re.escape("".join(_V3X_CLOCK_FONTS.values()))
    return re.sub(rf"\s*[\|•\-–—]?\s*[{_all_digits}]{{1,2}}:[{_all_digits}]{{2}}\s*$", "", (name or "").strip()).strip()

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
    import httpx
    _timeout = httpx.Timeout(connect=3.5, read=5.0, write=3.5, pool=3.5)
    async with httpx.AsyncClient(timeout=_timeout, follow_redirects=True) as http:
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
            except (httpx.ConnectTimeout, httpx.ConnectError, httpx.ReadTimeout):
                err = "عدم اتصال به سرور لایسنس؛ اینترنت خود را بررسی کنید."
                break
            except Exception as e:
                err = f"خطا در ارتباط با سرور: {e}"
    return "ERROR", err, ck, WEBSITE_URL, "pro"

_V3X_WS_RESET_PATCHED = False

def _v3x_disable_ws_periodic_reset():
    """حذف ری‌ست اجباری ۳۰ دقیقه‌ای WebSocket؛ ری‌ست خودکار کتابخانه از داخل تسک
    خودش، تسک reconnect را cancel و اتصال را وسط ارسال قطع می‌کرد."""
    global _V3X_WS_RESET_PATCHED
    if _V3X_WS_RESET_PATCHED:
        return
    _V3X_WS_RESET_PATCHED = True

    async def _v3x_ws_no_periodic_reset(self):
        try:
            while getattr(self, "_connected", False):
                await asyncio.sleep(3600.0)
        except asyncio.CancelledError:
            pass
        except Exception:
            pass

    for _pkg in ("splusthon", "telethon"):
        try:
            _ws_mod = importlib.import_module(f"{_pkg}.network.connection.websocket")
            _ws_cls = getattr(_ws_mod, "ConnectionWebSocket", None)
            if _ws_cls is not None and not getattr(_ws_cls, "_v3x_no_periodic_reset", False):
                _ws_cls._reconnect_loop = _v3x_ws_no_periodic_reset
                _ws_cls._v3x_no_periodic_reset = True
        except Exception:
            continue

def create_splus_client(sess_path: str = SESSION_PATH):
    try:
        _v3x_disable_ws_periodic_reset()
    except Exception:
        pass
    if sess_path == TG_SESSION_PATH or "v3x_tg_" in os.path.basename(sess_path):
        return _v3x_install_antiflood_shield(_V3XTelegramCompatClient(sess_path))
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
    # Disable silent internal FloodWait sleeps and hidden automatic retries so our pipeline
    # is the only place that paces/retries; prevents duplicate messages on server timeouts.
    for _attr, _val in (("flood_sleep_threshold", 0), ("_request_retries", 0), ("_raise_last_call_error", True)):
        try:
            if hasattr(c, _attr):
                setattr(c, _attr, _val)
        except Exception:
            pass
    boost_sqlite_session(c, sess_path)
    return _v3x_install_antiflood_shield(c)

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

def make_btn(label: str, on_click, bgcolor: str | None = None, color: str | None = None, height: int = 40, kind: str = "filled", expand: bool = False):
    if bgcolor is None:
        bgcolor = RED_PRIMARY
    if color is None:
        color = TEXT_WHITE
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

# === V3X_STABLE_SEND_GATE_BEGIN ===
def _v3x_extract_flood_seconds(ex):
    """استخراج دقیق ثانیه‌های FloodWait/SlowMode از هر نوع خطای سرور؛ در غیر این صورت None."""
    try:
        nm = type(ex).__name__.lower()
        secs = getattr(ex, "seconds", None)
        if secs is None:
            secs = getattr(ex, "capture", None)
        code = getattr(ex, "code", None)
        if secs is not None and ("flood" in nm or "slowmode" in nm or "slow_mode" in nm or "wait" in nm or code in (420, 429)):
            try:
                v = float(secs)
                return max(1.0, v)
            except Exception:
                pass
    except Exception:
        pass
    s = str(ex).lower()
    if any(k in s for k in ("flood_wait", "flood wait", "wait of", "slow_mode", "slowmode", "too many requests", "flood:", "rate limit", "http code 429")):
        m = re.search(r"(?:wait of|flood_wait[_ ]?|wait[_ ]?|slow_mode[_ ]?wait[_ ]?|slowmode[_ ]?|retry[_ -]?after[: ]*)[: ]*(\d+(?:\.\d+)?)", s)
        if m:
            try:
                return max(1.0, float(m.group(1)))
            except Exception:
                pass
        try:
            secs = getattr(ex, "seconds", None) or getattr(ex, "capture", None)
            if secs is not None:
                return max(1.0, float(secs))
        except Exception:
            pass
        return 5.0
    return None


def _v3x_classify_send_error(ex) -> str:
    """دسته‌بندی دقیق خطای ارسال: transport429 | flood | timeout | not_sent | forbidden | server | conn | entity | other"""
    try:
        nm = type(ex).__name__.lower()
        s = str(ex).lower()
        code = getattr(ex, "code", None)
        if ("invalidbuffer" in nm and code == 429) or ("http code 429" in s) or ("http_code_429" in s):
            return "transport429"
        if "invalidbuffer" in nm or "invalidbuffer" in s or "invalid checksum" in s or "invalid checksum" in nm:
            return "conn"
        if ("flood" in nm) or ("slowmode" in nm) or ("slow_mode" in s) or (code == 420) or any(
            k in s for k in ("flood_wait", "flood wait", "wait of", "slow_mode", "slowmode", "too many requests", "rate limit")
        ):
            return "flood"
        if isinstance(ex, (asyncio.TimeoutError, TimeoutError)) or "timeout" in nm or "timedout" in nm:
            return "timeout"
        if "cancel" in nm:
            return "cancel"
        if "v3x_not_sent" in s or "cannot send requests while disconnected" in s:
            return "not_sent"
        if any(n in nm for n in (
            "chatwriteforbidden", "userbanned", "channelforbidden", "chatforbidden", "chatadminrequired",
            "channelprivate", "channelpvt", "bannedrights", "usernotparticipant", "messageauthorrequired",
            "messageidinvalid", "messageempty",
        )) or any(k in s for k in ("forbidden", "banned", "kicked", "not enough rights", "chat_write_forbidden", "user_banned")):
            return "forbidden"
        if any(n in nm for n in ("servererror", "rpccallfail", "rpcmcgetfail", "interdccall", "interdccallrich")) or any(
            k in s for k in ("rpc_call_fail", "rpc_mcget_fail", "interdc_call", "internal server error", "internal_server_error")
        ):
            return "server"
        if any(n in nm for n in (
            "connectionerror", "clientconnectionerror", "clientoserror", "serverdisconnectederror",
            "oserror", "eof", "brokenpipe", "websocket", "connectionreset", "connectionaborted",
        )) or any(k in s for k in (
            "not connected", "disconnected", "connection closed", "connection reset", "connection aborted",
            "broken pipe", "server closed", "websocket", "eof", "no route to host", "getaddrinfo",
            "name resolution", "network is unreachable", "unexpected eof",
        )):
            return "conn"
        if any(n in nm for n in (
            "peeridinvalid", "username", "usernamenotoccupied", "channelinvalid", "chatinvalid",
            "userdeactivated", "inputuserdeactivated", "entity", "peer", "useridinvalid", "chatidinvalid",
        )) or any(k in s for k in (
            "peer_id_invalid", "peer id invalid", "username", "input entity", "entity", "no user has",
            "chat not found", "user not found", "peer not found", "channel not found",
        )):
            return "entity"
        if "invalid" in s and "buffer" not in s:
            return "entity"
    except Exception:
        pass
    return "other"


class _V3XSendGate:
    """دروازه سراسری ارسال با «تنظیم خودکار سرعت» بدون کالیبراسیون با FloodWait:

    * حالت پیش‌فرض «ارسال یکنواخت بدون قطع» روشن است. سرعت پایه از قبل امن
      انتخاب شده و «حداقل فاصله» (بیشترین سرعت مجاز) است: هر مقصد ۱ پیام در
      ثانیه و بین شروع پیام‌ها در کل حساب ۰.۴ ثانیه. دروازه هیچ‌وقت برای پیدا
      کردن سقف سرور تندتر از این امتحان نمی‌کند، پس هیچ مشتری‌ای مجبور نیست
      اول FloodWait بخورد تا سرعت درست پیدا شود.
    * اگر با همین سرعت امن (مثلاً به‌خاطر محدودیت جدید سرور یا SlowMode یک چت)
      FloodWait رخ داد، آن فاصله به‌عنوان سقف ممنوع یاد گرفته و ذخیره می‌شود،
      فاصله ۱.۳۵ برابر می‌شود و انتظار کامل + حاشیه امن انجام می‌شود. بعد از
      موفقیت‌های پیاپی، سرعت فقط تا همان سرعت پایه امن برمی‌گردد و هرگز از آن
      تندتر نمی‌شود تا FloodWait تکرار نشود.
    * فاصله هر مقصد و فاصله سراسری حساب جدا کنترل می‌شوند تا SlowMode یک چت
      تنظیم حساب‌سراسری را خراب نکند.
    * پروفایل مشترک: تنظیمات سرعتِ یادگرفته‌شده روی دستگاه تست‌کننده اول در
      pace_profile.json مخزن برنامه منتشر می‌شود و هر نصب جدید در شروع اجرا
      همان پروفایل را دانلود و ذخیره می‌کند؛ پس هیچ مشتری‌ای کالیبراسیون
      FloodWaitدار را تجربه نمی‌کند و همه از سرعت امنِ تست‌شده شروع می‌کنند.
    * اگر کاربر toggle را خاموش کند، هیچ فاصله‌ای اعمال نمی‌شود و ارسال رگباری
      است؛ در آن حالت FloodWait مشترک همه workerها را تا پایان زمان اعلام‌شده
      سرور متوقف و بعد ادامه می‌دهد و خطا در UI نمایش داده می‌شود.
    """

    _CFG_VER = 7
    # حداکثر سرعت: هیچ فاصله‌ای بین ارسال‌ها اعمال نمی‌شود
    _DEFAULT_PEER_GAP = 0.0
    _DEFAULT_SMOOTH_GLOBAL = 0.0
    _MIN_PEER_GAP = 0.0
    _MIN_SMOOTH_GLOBAL = 0.0
    _MAX_PEER_GAP = 10.0
    _MAX_SMOOTH_GLOBAL = 5.0
    _OK_STEP = 8
    _SAFETY = 1.10
    _PROFILE_URL = "https://raw.githubusercontent.com/krymyhady314-alt/selfbot/main/pace_profile.json"
    _PROFILE_CACHE = "v3x_pace_profile.json"

    def __init__(self):
        self._lock = asyncio.Lock()
        self._cfg_path = os.path.join(STORAGE_DIR, "v3x_pace.json")
        saved = load_json(self._cfg_path, {})
        if not isinstance(saved, dict) or saved.get("ver") != self._CFG_VER:
            # فایل قدیمی نسخه‌ای که فاصله‌های نامناسب ذخیره کرده بود نادیده گرفته می‌شود
            saved = {}
        def _num(key, default):
            try:
                return float(saved.get(key, default))
            except Exception:
                return default
        # حداکثر سرعت: فاصله‌ها همیشه صفر هستند و تنظیمات قدیمی/پروفایل نادیده گرفته می‌شوند
        self.gap = 0.0
        self.floor = 0.0
        self.peer_gap = 0.0
        self.smooth_global = 0.0
        self.peer_ceiling = 0.0
        self.global_ceiling = 0.0
        self._accel_ticks = 0
        try:
            self.last_flood = float(saved.get("last_flood", 0.0) or 0.0)
        except Exception:
            self.last_flood = 0.0
        self.flood_until = 0.0
        self.next_global = 0.0
        self.peer_next = {}
        self.ok_streak = 0
        self.flood_events = 0
        # پروفایل مشترک تست‌کننده اول (کش‌شده روی این دستگاه) روی مقادیر محلی اعمال می‌شود
        try:
            cached_profile = load_json(os.path.join(STORAGE_DIR, self._PROFILE_CACHE), {})
            if isinstance(cached_profile, dict):
                self._apply_profile_locked(cached_profile)
        except Exception:
            pass

    def _apply_profile_locked(self, data) -> bool:
        """حداکثر سرعت: پروفایل سرعت مشترک اعمال نمی‌شود تا ارسال کند نشود."""
        return False

    async def refresh_profile(self):
        """حداکثر سرعت: دریافت پروفایل کندکننده غیرفعال است."""
        return False

    def export_profile(self) -> dict:
        """خروجی آماده برای انتشار در pace_profile.json (تنظیمات سرعت این دستگاه)."""
        return {
            "ver": self._CFG_VER,
            "peer_gap": round(self.peer_gap, 4),
            "smooth_global": round(self.smooth_global, 4),
            "peer_ceiling": round(self.peer_ceiling, 4),
            "global_ceiling": round(self.global_ceiling, 4),
            "updated": time.time(),
        }

    def _save_locked(self):
        try:
            save_json(self._cfg_path, {
                "ver": self._CFG_VER,
                "gap": round(self.gap, 4),
                "floor": round(self.floor, 4),
                "peer_gap": round(self.peer_gap, 4),
                "smooth_global": round(self.smooth_global, 4),
                "peer_ceiling": round(self.peer_ceiling, 4),
                "global_ceiling": round(self.global_ceiling, 4),
                "last_flood": self.last_flood,
                "updated": time.time(),
            })
        except Exception:
            pass

    def effective_gap(self, smooth: bool = True) -> float:
        if smooth:
            return self.gap
        return 0.0

    async def wait_turn(self, peer_key: str, is_running, smooth: bool = True) -> bool:
        """حداکثر سرعت: بدون هیچ فاصله‌ای فوراً اجازه ارسال می‌دهد."""
        if not is_running():
            return False
        while True:
            if not is_running():
                return False
            async with self._lock:
                now = time.monotonic()
                if self.flood_until > now:
                    delay = min(0.25, self.flood_until - now)
                else:
                    return True
            await asyncio.sleep(delay)

    async def on_flood(self, seconds, peer_key: str = "", scope: str = "both"):
        return 0.0, False, 0.0

    async def on_success(self):
        """بعد از موفقیت‌های پیاپی، اگر به‌خاطر FloodWait کند شده باشد تا سرعت پایه امن برمی‌گردد."""
        async with self._lock:
            self.ok_streak += 1
            changed = False
            if self.ok_streak >= self._OK_STEP:
                self.ok_streak = 0
                # هرچه سقف یادگرفته‌شده بزرگ‌تر باشد، حد پایین فاصله (سرعت بیشینه)
                # هم بالاتر می‌رود؛ ۱۰٪ حاشیه امن از آخرین سرعت FloodWaitدار.
                p_floor = (self.peer_ceiling * self._SAFETY) if self.peer_ceiling > 0 else 0.0
                p_floor = min(self._MAX_PEER_GAP, max(self._MIN_PEER_GAP, p_floor))
                if self.peer_gap > p_floor + 1e-4:
                    new_p = max(p_floor, self.peer_gap * 0.90)
                    if new_p < self.peer_gap - 1e-4:
                        self.peer_gap = new_p
                        changed = True
                g_floor = (self.global_ceiling * self._SAFETY) if self.global_ceiling > 0 else 0.0
                g_floor = min(self._MAX_SMOOTH_GLOBAL, max(self._MIN_SMOOTH_GLOBAL, g_floor))
                if self.smooth_global > g_floor + 1e-4:
                    new_g = max(g_floor, self.smooth_global * 0.93)
                    if new_g < self.smooth_global - 1e-4:
                        self.smooth_global = new_g
                        changed = True
                if self.gap > self.floor + 0.001:
                    new_s = max(self.floor, self.gap * 0.95)
                    if new_s < self.gap - 0.0001:
                        self.gap = new_s
                        changed = True
                if changed:
                    self._accel_ticks += 1
                    self._save_locked()
# === V3X_STABLE_SEND_GATE_END ===

# === V3X_EDIT_MSG_BEGIN ===
# قابلیت «ادیت پیام» (فقط Ultra): هر پیام خروجی کاربر چند بار با تغییر کوچک
# شبیه متن اصلی ادیت می‌شود و آخرین ادیت دقیقاً متن اصلی است.
_V3X_EDIT_MSG_DEFAULTS = {"enabled": False, "edit_count": 5, "edit_interval_sec": 0.5, "heart_enabled": False}
# فقط قلب‌های ساده و یکدست (شکل ثابت) با چرخه رنگ آرام مثل RGB
_V3X_HEARTS = ("❤️", "🧡", "💛", "💚", "💙", "💜", "🤎", "🖤", "🤍")
# متن‌های ادیت پیام: به ترتیب روی پیام اصلی اضافه می‌شوند و آخرین ادیت متن اصلی است
_V3X_EDIT_MSG_LINES = (
    "خامنه ای کسکشه",
    "خامنه کیری",
    "سلام خ",
    "سلم",
    "دلام ارجیبی",
)
_V3X_EDIT_START_DELAY = 0.0
_V3X_HEART_START_DELAY = 0.0
# سرعت قلب رنگی: شروع فوری (۰ ثانیه) و چرخش سریع و روان (۰٫۲ ثانیه) بدون صف و انتظار FloodWait
_V3X_HEART_INTERVAL = 0.2
_V3X_ENEMY_DEFAULTS = {"enabled": False, "reply_messages": [], "enemies": {}}
_V3X_OFFLINE_DEFAULTS = {"enabled": False, "pairs": []}

def _v3x_edit_msg_parse_number(raw, fallback):
    try:
        s = str(raw).translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
        s = s.strip().replace(",", ".").replace("٫", ".").replace("/", ".")
        s = re.sub(r"[^0-9.\-]", "", s)
        return float(s) if s not in ("", "-", ".", "-.") else float(fallback)
    except Exception:
        return float(fallback)

def _v3x_edit_msg_sanitize(cfg):
    cfg = cfg if isinstance(cfg, dict) else {}
    count = int(round(_v3x_edit_msg_parse_number(cfg.get("edit_count", 5), 5)))
    interval = _v3x_edit_msg_parse_number(cfg.get("edit_interval_sec", 0.5), 0.5)
    return {
        "enabled": bool(cfg.get("enabled", False)),
        "edit_count": max(1, count),
        "edit_interval_sec": max(0.0, interval),
        "heart_enabled": bool(cfg.get("heart_enabled", False)),
    }

def _v3x_edit_msg_variant(original, idx):
    # ادیت‌های میانی فقط متن جمله تعیین‌شده هستند (بدون متن اصلی)؛
    # ادیت آخر در موتور ادیت متن اصلی را برمی‌گرداند.
    return _V3X_EDIT_MSG_LINES[idx % len(_V3X_EDIT_MSG_LINES)]


class _V3XSpecialEvent:
    __slots__ = ("is_private", "is_group", "is_channel", "chat_id", "out")
    def __init__(self, is_private=False, is_group=False, is_channel=False, chat_id=None, out=True):
        self.is_private = bool(is_private)
        self.is_group = bool(is_group)
        self.is_channel = bool(is_channel)
        self.chat_id = chat_id
        self.out = bool(out)


class _V3XSpecialMsg:
    __slots__ = ("id", "reply_to_msg_id", "out", "message", "raw_text")
    def __init__(self, msg_id=None, reply_to_msg_id=None, out=True, text=""):
        self.id = msg_id
        self.reply_to_msg_id = reply_to_msg_id
        self.out = bool(out)
        self.message = text or ""
        self.raw_text = text or ""


def _v3x_mark_peer_id(peer):
    if peer is None:
        return None
    try:
        from splusthon import utils as _v3x_su
        v = _v3x_su.get_peer_id(peer)
        if v is not None:
            return v
    except Exception:
        pass
    try:
        from telethon import utils as _v3x_tu
        v = _v3x_tu.get_peer_id(peer)
        if v is not None:
            return v
    except Exception:
        pass
    try:
        nm = type(peer).__name__
        if nm in ("PeerUser", "InputPeerUser", "InputPeerUserFromMessage"):
            return getattr(peer, "user_id", None)
        if nm == "PeerChat":
            return -int(getattr(peer, "chat_id", 0) or 0)
        if nm == "PeerChannel":
            return -1000000000000 - int(getattr(peer, "channel_id", 0) or 0)
    except Exception:
        pass
    return None


def _v3x_peer_is_pv(peer) -> bool:
    if peer is None:
        return False
    nm = type(peer).__name__
    if nm in ("InputPeerSelf", "PeerSelf", "InputPeerUser", "PeerUser", "InputPeerUserFromMessage", "User"):
        return True
    if nm in ("InputPeerChat", "PeerChat", "InputPeerChannel", "PeerChannel", "InputPeerChannelFromMessage", "Chat", "Channel"):
        return False
    return getattr(peer, "user_id", None) is not None and getattr(peer, "chat_id", None) is None and getattr(peer, "channel_id", None) is None

def _v3x_peer_target(peer, raw_t=""):
    """(chat_id, is_private, is_group, is_channel) برای مقصد ارسال."""
    chat_id = _v3x_mark_peer_id(peer)
    nm = type(peer).__name__ if peer is not None else ""
    is_private = nm in ("InputPeerUser", "InputPeerSelf", "PeerUser", "PeerSelf", "InputPeerUserFromMessage")
    is_channel = nm in ("InputPeerChannel", "PeerChannel", "InputPeerChannelFromMessage")
    is_group = nm in ("InputPeerChat", "PeerChat")
    if chat_id is None:
        t = str(raw_t or "").strip()
        if t.lstrip("-").isdigit():
            v = int(t)
            chat_id = v
    if chat_id is not None and not (is_private or is_group or is_channel):
        if chat_id > 0:
            is_private = True
        elif str(chat_id).startswith("-100"):
            is_channel = True
        else:
            is_group = True
    return chat_id, is_private, is_group, is_channel


def _v3x_extract_sent_id(res, rand_id=None):
    """استخراج message_id از پاسخ ارسال (Message یا Updates / UpdateShort*)."""
    if res is None:
        return None
    try:
        nm = type(res).__name__
        if nm in ("UpdateShortSentMessage", "UpdateShortMessage", "UpdateShortChatMessage"):
            return getattr(res, "id", None) or getattr(res, "message_id", None)
        if nm in ("Message", "MessageService"):
            return getattr(res, "id", None)
        if not hasattr(res, "updates") and hasattr(res, "id") and hasattr(res, "peer_id"):
            return getattr(res, "id", None)
        best = None
        for u in (getattr(res, "updates", None) or []):
            unm = type(u).__name__
            if unm == "UpdateMessageID":
                if rand_id is not None and getattr(u, "random_id", None) == rand_id:
                    mid = getattr(u, "id", None)
                    if mid:
                        return mid
                mid = getattr(u, "id", None)
            elif unm in ("UpdateNewMessage", "UpdateNewChannelMessage"):
                mid = getattr(getattr(u, "message", None), "id", None)
            elif unm == "UpdateShortSentMessage":
                mid = getattr(u, "id", None)
            else:
                mid = None
            if mid:
                best = mid if best is None else max(best, mid)
        for m in (getattr(res, "messages", None) or []):
            mid = getattr(m, "id", None) or getattr(m, "message_id", None)
            if mid and bool(getattr(m, "out", True)):
                best = mid if best is None else max(best, mid)
        if best is not None:
            return best
        if isinstance(res, dict):
            for k in ("id", "message_id", "msg_id"):
                v = res.get(k)
                if isinstance(v, int) and v > 0:
                    return v
            for u in (res.get("updates") or []):
                if isinstance(u, dict):
                    v = u.get("id") or u.get("message_id")
                    if isinstance(v, int) and v > 0:
                        best = v if best is None else max(best, v)
            return best
    except Exception:
        pass
    return None


def _v3x_special_normalize(text):
    s = str(text or "").replace("ي", "ی").replace("ك", "ک").replace("\u200c", " ")
    s = re.sub(r"\s+", " ", s.strip().lower())
    return s.strip(" .!؟?،,؛;:")


def _v3x_obj_timestamp(obj):
    """زمان پیام به صورت ثانیه epoch؛ اگر در دسترس نبود None."""
    try:
        d = obj.get("date") if isinstance(obj, dict) else getattr(obj, "date", None)
        if d is None:
            return None
        if isinstance(d, (int, float)):
            v = float(d)
            return v / 1000.0 if v > 1e11 else v
        if hasattr(d, "timestamp"):
            return float(d.timestamp())
    except Exception:
        pass
    return None

def _v3x_enemy_sanitize(cfg):
    cfg = cfg if isinstance(cfg, dict) else {}
    raw_msgs = cfg.get("reply_messages") or []
    if isinstance(raw_msgs, str):
        raw_msgs = raw_msgs.splitlines()
    messages = []
    for m in raw_msgs if isinstance(raw_msgs, list) else []:
        m = str(m or "").strip()
        if m and m not in messages:
            messages.append(m)
    enemies = {}
    raw_enemies = cfg.get("enemies") if isinstance(cfg.get("enemies"), dict) else {}
    for k, v in raw_enemies.items():
        name = v.get("name", "") if isinstance(v, dict) else str(v or "")
        enemies[str(k)] = {"name": str(name or "")[:80]}
    return {"enabled": bool(cfg.get("enabled", False)), "reply_messages": messages, "enemies": enemies}

def _v3x_offline_sanitize(cfg):
    cfg = cfg if isinstance(cfg, dict) else {}
    pairs, seen = [], set()
    for p in cfg.get("pairs") if isinstance(cfg.get("pairs"), list) else []:
        if not isinstance(p, dict):
            continue
        trigger = str(p.get("trigger") or "").strip()
        response = str(p.get("response") or "").strip()
        key = _v3x_special_normalize(trigger)
        if not trigger or not response or not key or key in seen:
            continue
        seen.add(key)
        pairs.append({"trigger": trigger, "response": response})
    return {"enabled": bool(cfg.get("enabled", False)), "pairs": pairs}
# === V3X_EDIT_MSG_END ===

async def main(page: ft.Page):
    page.title, page.bgcolor, page.theme_mode, page.scroll, page.rtl = "V3X Selfbot", BG_GALAXY, ft.ThemeMode.DARK, ft.ScrollMode.AUTO, True
    page.padding = ft.Padding.only(top=32, left=10, right=10, bottom=10)

    # اولین فریم مفید در همان میلی‌ثانیه‌های اول (قبل از هر کار سنگین/شبکه/زیرپروسه)
    try:
        page.controls.clear()
        page.add(ft.Container(
            expand=True, alignment=ft.Alignment.CENTER,
            content=ft.Column(spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                ft.Text("V3X SELFBOT", size=24, weight=ft.FontWeight.BOLD, color=RED_NEON),
                ft.Text("⚡ در حال آماده‌سازی...", size=12, color=TEXT_MUTED),
            ]),
        ))
        page.update()
    except Exception:
        pass

    did = await asyncio.to_thread(get_device_id)
    clock_cfg = load_json(CLOCK_CFG_FILE, {"enabled": False, "base_first": "", "base_last": "", "style": "bold", "target_field": "first", "sep": "|", "bg_keep_alive": True})
    grp_bot_cfg = load_json(GRP_BOT_FILE, {"bot_id": "", "active_groups": []})
    edit_msg_cfg = _v3x_edit_msg_sanitize(load_json(EDIT_MSG_CFG_FILE, dict(_V3X_EDIT_MSG_DEFAULTS)))
    enemy_cfg = _v3x_enemy_sanitize(load_json(ENEMY_CFG_FILE, dict(_V3X_ENEMY_DEFAULTS)))
    offline_cfg = _v3x_offline_sanitize(load_json(OFFLINE_CFG_FILE, dict(_V3X_OFFLINE_DEFAULTS)))
    rec_lock, clk_lock = asyncio.Lock(), asyncio.Lock()
    sched_lock = asyncio.Lock()
    now_t = datetime.datetime.now(TEHRAN_TZ)

    # === V3X_TG_PACER_HELPER ===
    async def _v3x_tg_pace(client_obj=None):
        # حداکثر سرعت: هیچ مکثی بین ارسال‌ها در تلگرام اعمال نمی‌شود
        return

    def _active_paths():
        if st.get("platform") == "telegram":
            return TG_SESSION_PATH, TG_SAVED_MSGS_FILE, TG_CLOCK_CFG_FILE, TG_CHAN_SCHED_FILE, TG_GRP_BOT_FILE
        return SESSION_PATH, SAVED_MSGS_FILE, CLOCK_CFG_FILE, CHAN_SCHED_FILE, GRP_BOT_FILE

    st = {
        "client": None, "platform": "soroush", "_bg_gen": 0, "plan": "pro", "my_ids": set(), "phone": "", "hash": None, "need_2fa": False, "bg_started": False,
        "last_clock_min": "", "last_clock_sync_str": "هنوز آپدیت نشده", "last_net_ok": 0.0, "last_rec_ts": 0.0,
        "active_tab": "chats", "chat_filter": "all", "dialogs": [], "dialogs_loading": True, "on_dlg_cb": None,
        "selected_targets": {}, "active_target": "", "recent_messages": [], "reply_to_id": None, "reply_to_preview": "", "reply_chat_id": "",
        "multi_messages": load_json(SAVED_MSGS_FILE, ["سلام!", "چطوری؟", "خوبی؟", "چه خبر؟", "پیام تست V3X"]),
        "multi_rounds": "10", "multi_rate": "5", "multi_delay": "0", "multi_running": False, "multi_status": "آماده ارسال چندتایی",
        "turbo_count": "100", "turbo_rate": "5", "turbo_delay": "0", "turbo_running": False, "turbo_status": "آماده ارسال توربو",
        "anti_lag": True, "smooth_pace": True, "reply_hop": False, "entity_cache": {}, "dialog_entities": {},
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
    send_gate = _V3XSendGate()
    _V3X_GOD_STATE["send_gate"] = send_gate
    _V3X_GOD_STATE["fwd_alive"] = lambda: bool(st.get("fwd_running"))
    # دریافت پروفایل سرعت تست‌کننده اول از مخزن (غیرمسدودکننده) تا همه نصب‌های جدید
    # همان تنظیمات امن را داشته باشند و کسی FloodWait کالیبراسیون نخورد.
    try:
        st["_pace_profile_task"] = asyncio.create_task(send_gate.refresh_profile())
    except Exception:
        pass
    _v3x_start_rgb_theme(page)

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
        try:
            if not _V3X_GOD_STATE.get("logged_in", False):
                page.update()
                return
            now_u = time.monotonic()
            if (_V3X_GOD_STATE["sending_active"] or _V3X_GOD_STATE["flood_mode"]) and (now_u - st.get("_last_page_up", 0.0) < 0.22):
                return
            st["_last_page_up"] = now_u
            page.update()
        except Exception:
            pass

    def up_ctrl(c):
        try:
            if getattr(c, "page", None) is not None: c.update()
        except Exception: pass

    def log(txt: str, col: str = TEXT_MUTED):
        now_lg = time.monotonic()
        if (_V3X_GOD_STATE["sending_active"] or _V3X_GOD_STATE["flood_mode"]) and col != RED_NEON and (now_lg - st.get("_last_lg_ts", 0.0) < 0.75):
            return
        st["_last_lg_ts"] = now_lg
        if st["turbo_running"] or st["multi_running"]: return
        logs.controls.insert(0, ft.Text(f"[{time.strftime('%H:%M:%S')}] {txt}", size=11, color=col))
        del logs.controls[10:]
        up_ctrl(logs) if getattr(logs, "page", None) else safe_up()

    def get_client():
        if st["client"] is None: st["client"] = create_splus_client(_active_paths()[0])
        return st["client"]

    # === V3X_EDIT_MSG_ENGINE_BEGIN ===

    def _edit_msg_cfg_path():
        return TG_EDIT_MSG_CFG_FILE if st.get("platform") == "telegram" else EDIT_MSG_CFG_FILE

    def _enemy_cfg_path():
        return TG_ENEMY_CFG_FILE if st.get("platform") == "telegram" else ENEMY_CFG_FILE

    def _offline_cfg_path():
        return TG_OFFLINE_CFG_FILE if st.get("platform") == "telegram" else OFFLINE_CFG_FILE

    def _save_edit_msg_cfg():
        clean = _v3x_edit_msg_sanitize(edit_msg_cfg)
        edit_msg_cfg.clear(); edit_msg_cfg.update(clean)
        save_json(_edit_msg_cfg_path(), dict(edit_msg_cfg))
        return edit_msg_cfg

    def _save_enemy_cfg():
        clean = _v3x_enemy_sanitize(enemy_cfg)
        enemy_cfg.clear(); enemy_cfg.update(clean)
        save_json(_enemy_cfg_path(), dict(enemy_cfg))
        return enemy_cfg

    def _save_offline_cfg():
        clean = _v3x_offline_sanitize(offline_cfg)
        offline_cfg.clear(); offline_cfg.update(clean)
        save_json(_offline_cfg_path(), dict(offline_cfg))
        return offline_cfg

    def _edit_msg_active():
        return bool(edit_msg_cfg.get("enabled")) and st.get("plan") == "ultra"

    def _heart_active():
        return bool(edit_msg_cfg.get("heart_enabled")) and st.get("plan") == "ultra"

    # === V3X_SPECIAL_AUTO_MARK_BEGIN ===
    # نشان‌گذاری پاسخ‌های خودکار (انمی/آفلاین) تا قلب/ادیت روی خودشان اجرا نشود.
    # هیچ صف، قفل یا انتظار FloodWait مشترکی بین قابلیت‌های ویژه وجود ندارد؛
    # هر درخواست بلافاصله همان لحظه ارسال/ادیت می‌شود.
    def _sp_mark_auto_sent(chat_id, text):
        """پیام‌های پاسخ خودکار (انمی/آفلاین) نباید قلب رنگی یا ادیت بخورند."""
        try:
            auto = st.get("_sp_auto_sent")
            if not isinstance(auto, dict):
                auto = {}
                st["_sp_auto_sent"] = auto
            now = time.monotonic()
            for k in [k for k, e in auto.items() if not isinstance(e, (int, float)) or e <= now]:
                auto.pop(k, None)
            auto[(str(chat_id), str(text or "").strip())] = now + 25.0
            if len(auto) > 200:
                for k in list(auto.keys())[:len(auto) - 200]:
                    auto.pop(k, None)
        except Exception:
            pass

    def _sp_consume_auto_sent(chat_id, text):
        try:
            auto = st.get("_sp_auto_sent")
            if not isinstance(auto, dict):
                return False
            now = time.monotonic()
            for k in [k for k, e in auto.items() if not isinstance(e, (int, float)) or e <= now]:
                auto.pop(k, None)
            key = (str(chat_id), str(text or "").strip())
            exp = auto.get(key)
            if exp is not None and exp > now:
                auto.pop(key, None)
                return True
        except Exception:
            pass
        return False
    # === V3X_SPECIAL_AUTO_MARK_END ===

    async def _edit_msg_call(cli, chat_id, msg_id, text, entities=None):
        fn = getattr(cli, "edit_message", None)
        if not callable(fn):
            raise RuntimeError("متد edit_message در این کلاینت نیست")
        target = st["entity_cache"].get(str(chat_id), chat_id)
        makers = []
        if entities:
            makers.append((lambda t=target: fn(t, msg_id, text, formatting_entities=entities), True))
        makers.append((lambda t=target: fn(t, msg_id, text), target is not chat_id))
        if target is not chat_id:
            if entities:
                makers.append((lambda: fn(chat_id, msg_id, text, formatting_entities=entities), True))
            makers.append((lambda: fn(chat_id, msg_id, text), False))
        last_err = None
        for make, can_fallback in makers:
            try:
                r = make()
                if inspect.isawaitable(r):
                    await r
                return True
            except Exception as ex:
                last_err = ex
                if can_fallback:
                    continue
                raise
        if last_err is not None:
            raise last_err
        return False

    async def _special_send_reply(cli, chat_id, msg_id, text):
        # ارسال فوری و مستقیم؛ بدون صف، بدون قفل و بدون انتظار FloodWait.
        # اگر اتصال لحظه‌ای ناسالم باشد سریع بازیابی می‌شود.
        if _v3x_conn_phase(cli) != "ok":
            try:
                await ensure_online(cli, False)
            except Exception:
                pass
        _sp_mark_auto_sent(chat_id, text)
        target = st["entity_cache"].get(str(chat_id), chat_id)
        try:
            r = cli.send_message(target, text, reply_to=msg_id)
        except TypeError:
            r = cli.send_message(target, text)
        except Exception:
            if target is not chat_id:
                try:
                    r = cli.send_message(chat_id, text, reply_to=msg_id)
                except TypeError:
                    r = cli.send_message(chat_id, text)
            else:
                raise
        if inspect.isawaitable(r):
            await r
        return True

    def _reply_to_id(msg):
        rid = getattr(msg, "reply_to_msg_id", None) or getattr(msg, "reply_to_message_id", None)
        if rid:
            return rid
        rep = getattr(msg, "reply_to", None)
        return getattr(rep, "reply_to_msg_id", None) or getattr(rep, "reply_to_message_id", None)

    async def _fetch_message(cli, chat_id, msg_id):
        try:
            target = st["entity_cache"].get(str(chat_id), chat_id)
            r = cli.get_messages(target, ids=msg_id)
            if inspect.isawaitable(r):
                r = await r
            if isinstance(r, (list, tuple)):
                return r[0] if r else None
            return r
        except Exception:
            return None

    def _display_name(obj):
        if obj is None:
            return ""
        first = str(getattr(obj, "first_name", "") or "").strip()
        last = str(getattr(obj, "last_name", "") or "").strip()
        if first or last:
            return f"{first} {last}".strip()
        title = str(getattr(obj, "title", "") or "").strip()
        if title:
            return title
        username = str(getattr(obj, "username", "") or "").strip()
        return f"@{username}" if username else ""

    async def _edit_msg_run(cli, chat_id, msg_id, original, entities=None, heart=False, heart_token=None):
        cfg = _v3x_edit_msg_sanitize(edit_msg_cfg)
        do_edit = bool(cfg.get("enabled")) and st.get("plan") == "ultra"
        if do_edit and not heart:
            pass
        elif do_edit and heart:
            # اگر همزمان ادیت پیام و قلب رنگی روشن باشند، اول ادیت پیام اجرا می‌شود و بعد قلب رنگی شروع می‌شود
            total, interval = cfg["edit_count"], cfg["edit_interval_sec"]
            done_intermediate = False
            def _edit_alive_both():
                return _edit_msg_active() and st.get("client") is cli
            try:
                for idx in range(max(1, total - 1)):
                    if not _edit_alive_both():
                        break
                    if idx > 0 and interval > 0:
                        await asyncio.sleep(interval)
                    elif idx == 0 and _V3X_EDIT_START_DELAY > 0:
                        await asyncio.sleep(_V3X_EDIT_START_DELAY)
                    if not _edit_alive_both():
                        break
                    variant = _v3x_edit_msg_variant(original, idx)
                    if len(variant) > 4000:
                        break
                    await _edit_msg_call(cli, chat_id, msg_id, variant, None)
                    done_intermediate = True
            except Exception as ex:
                log(f"✏️ ادیت پیام متوقف شد: {ex}", RED_NEON)
            finally:
                if done_intermediate:
                    try:
                        if interval > 0:
                            await asyncio.sleep(interval)
                        await _edit_msg_call(cli, chat_id, msg_id, original, entities)
                        st["edit_msg_done"] = int(st.get("edit_msg_done", 0)) + 1
                    except Exception:
                        pass
        if heart:
            # قلب رنگی دائمی (در پی‌وی و گپ) با سرعت کنترل‌شده می‌چرخد و فقط با خاموش کردن تیک متوقف می‌شود
            base = re.sub(r"[\s❤️🧡💛💚💙💜🖤🤍🤎💖💗💓\ufe0f]+$", "", original).rstrip()
            final_text = f"{base} ❤️" if base else "❤️"
            def _heart_variant(idx):
                return f"{base} {_V3X_HEARTS[idx % len(_V3X_HEARTS)]}" if base else _V3X_HEARTS[idx % len(_V3X_HEARTS)]
            def _heart_still_on():
                return _heart_active() and st.get("client") is cli
            idx, done, errors = 0, False, 0
            if st.get("heart_started_note") != id(cli):
                st["heart_started_note"] = id(cli)
                log("❤️ قلب رنگی شروع شد؛ تا تیکش را خاموش نکنی ادامه دارد", "#10B981")
            try:
                while _heart_still_on():
                    # اولین قلب بلافاصله و بدون هیچ مکثی (< 1ms) می‌نشیند
                    if idx > 0 and _V3X_HEART_INTERVAL > 0:
                        await asyncio.sleep(_V3X_HEART_INTERVAL)
                    elif idx == 0 and _V3X_HEART_START_DELAY > 0:
                        await asyncio.sleep(_V3X_HEART_START_DELAY)
                    if not _heart_still_on():
                        break
                    try:
                        await _edit_msg_call(cli, chat_id, msg_id, _heart_variant(idx), None)
                        idx += 1
                        done = True
                        errors = 0
                    except asyncio.CancelledError:
                        raise
                    except Exception as ex:
                        es = str(ex).lower()
                        if any(k in es for k in ("messageidinvalid", "message_id_invalid", "messagedeleted", "message_deleted", "messageauthorrequired", "chatadminrequired", "chatwriteforbidden", "userbannedinchannel")):
                            break
                        errors += 1
                        if errors <= 2:
                            log(f"❤️ خطای قلب رنگی، ادامه می‌دهد: {ex}", RED_NEON)
                        await asyncio.sleep(0.1)
            finally:
                if done:
                    try:
                        await _edit_msg_call(cli, chat_id, msg_id, final_text, None)
                    except Exception:
                        pass
            return
        total, interval = cfg["edit_count"], cfg["edit_interval_sec"]
        done_intermediate = False
        def _edit_alive():
            return _edit_msg_active() and st.get("client") is cli
        try:
            for idx in range(max(1, total - 1)):
                if not _edit_alive():
                    break
                # اولین ادیت بلافاصله و بدون هیچ مکثی (< 1ms) شروع می‌شود
                if idx > 0 and interval > 0:
                    await asyncio.sleep(interval)
                elif idx == 0 and _V3X_EDIT_START_DELAY > 0:
                    await asyncio.sleep(_V3X_EDIT_START_DELAY)
                if not _edit_alive():
                    break
                variant = _v3x_edit_msg_variant(original, idx)
                if len(variant) > 4000:
                    break
                # ادیت‌های میانی فقط جمله هستند و متن اصلی را ندارند؛ بدون entities متن اصلی
                try:
                    await _edit_msg_call(cli, chat_id, msg_id, variant, None)
                    done_intermediate = True
                except Exception:
                    await _edit_msg_call(cli, chat_id, msg_id, variant, None)
                    done_intermediate = True
        except Exception as ex:
            log(f"✏️ ادیت پیام متوقف شد: {ex}", RED_NEON)
        finally:
            # حتی اگر وسط کار خاموش شد یا خطا خورد، متن اصلی برگردانده می‌شود
            if done_intermediate:
                try:
                    if interval > 0:
                        await asyncio.sleep(interval)
                    await _edit_msg_call(cli, chat_id, msg_id, original, entities)
                    st["edit_msg_done"] = int(st.get("edit_msg_done", 0)) + 1
                    log("✏️ ادیت پیام انجام شد و متن اصلی برگشت ✅", "#10B981")
                except Exception as ex:
                    log(f"✏️ برگرداندن متن اصلی ناموفق بود: {ex}", RED_NEON)

    async def _enemy_command(cli, event, msg, chat_id, msg_id, add):
        try:
            reply_id = _reply_to_id(msg)
            target_id, target_name = None, ""
            if reply_id:
                orig = await _fetch_message(cli, chat_id, reply_id)
                if orig is not None:
                    if getattr(orig, "out", False):
                        await _special_send_reply(cli, chat_id, msg_id, "⚠️ نمی‌توانی خودت را انمی کنی.")
                        return
                    target_id = getattr(orig, "sender_id", None) or _v3x_mark_peer_id(getattr(orig, "from_id", None))
                    target_name = _display_name(getattr(orig, "sender", None))
            elif getattr(event, "is_private", False):
                target_id = chat_id
            if target_id is None:
                await _special_send_reply(cli, chat_id, msg_id, "⚠️ روی پیام طرف ریپلای کن و بنویس «افزودن انمی» یا «حذف انمی».")
                return
            if str(target_id) in {str(x) for x in st.get("my_ids", set())}:
                await _special_send_reply(cli, chat_id, msg_id, "⚠️ نمی‌توانی خودت را انمی کنی.")
                return
            if not target_name:
                try:
                    cached_ent = st["entity_cache"].get(str(target_id))
                    if cached_ent is not None:
                        target_name = _display_name(cached_ent)
                    else:
                        ent = cli.get_entity(target_id)
                        if inspect.isawaitable(ent):
                            ent = await ent
                        target_name = _display_name(ent)
                except Exception:
                    pass
            target_name = target_name or str(target_id)
            if add:
                enemy_cfg["enemies"][str(target_id)] = {"name": target_name}
                _save_enemy_cfg()
                text = f"✅ انمی مشخص شد\n👤 {target_name}\n🆔 {target_id}"
            else:
                existed = enemy_cfg["enemies"].pop(str(target_id), None)
                _save_enemy_cfg()
                text = f"✅ انمی حذف شد\n👤 {target_name}\n🆔 {target_id}" if existed else f"ℹ️ این کاربر توی لیست انمی نبود\n👤 {target_name}\n🆔 {target_id}"
            await _special_send_reply(cli, chat_id, msg_id, text)
            log(f"⚔️ {text.splitlines()[0]}: {target_name} ({target_id})", "#10B981")
        except Exception as ex:
            log(f"⚔️ خطای انمی: {ex}", RED_NEON)

    async def _enemy_reply(cli, chat_id, msg_id, sender_id):
        try:
            if st.get("plan") != "ultra" or not enemy_cfg.get("enabled"):
                return
            if str(sender_id) not in enemy_cfg.get("enemies", {}):
                return
            messages = enemy_cfg.get("reply_messages") or []
            if not messages:
                return
            await _special_send_reply(cli, chat_id, msg_id, random.choice(messages))
            log("⚔️ به پیام انمی جواب داده شد", "#10B981")
        except Exception as ex:
            log(f"⚔️ خطای جواب انمی: {ex}", RED_NEON)

    async def _offline_reply(cli, event, msg, chat_id, msg_id, pair):
        try:
            if st.get("plan") != "ultra" or not offline_cfg.get("enabled"):
                return
            if not getattr(event, "is_private", False):
                if not getattr(event, "is_group", False):
                    return
                reply_id = _reply_to_id(msg)
                if not reply_id:
                    return
                orig = await _fetch_message(cli, chat_id, reply_id)
                if orig is None:
                    return
                mine = bool(getattr(orig, "out", False))
                if not mine:
                    if not st.get("my_ids"):
                        await get_my_ids(cli)
                    orig_sid = getattr(orig, "sender_id", None) or _v3x_mark_peer_id(getattr(orig, "from_id", None))
                    mine = str(orig_sid or "") in {str(x) for x in st.get("my_ids", set())}
                if not mine:
                    return
            await _special_send_reply(cli, chat_id, msg_id, pair["response"])
            log("🌙 آفلاین مود جواب داد ✅", "#10B981")
        except Exception as ex:
            log(f"🌙 خطای آفلاین مود: {ex}", RED_NEON)

    # === V3X_SPECIAL_STANDBY_BEGIN ===
    _special_seen = {}

    def _special_any_active():
        return bool(edit_msg_cfg.get("enabled") or edit_msg_cfg.get("heart_enabled") or enemy_cfg.get("enabled") or offline_cfg.get("enabled"))

    def _special_seen_mark(kind, chat_id, msg_id):
        """جلوگیری از پردازش دوباره یک پیام (رویداد + هوک خام + ارسال مستقیم)"""
        if msg_id is None:
            return True
        key = (kind, str(chat_id), str(msg_id))
        now = time.monotonic()
        if key in _special_seen:
            if now - _special_seen[key] <= 600:
                return False
        if len(_special_seen) > 1000:
            for k, ts in list(_special_seen.items()):
                if now - ts > 600:
                    _special_seen.pop(k, None)
            if len(_special_seen) > 1500:
                _special_seen.clear()
        _special_seen[key] = now
        return True

    def _special_schedule_outgoing(cli, chat_id, msg_id, text, entities=None, reply_to_id=None,
                                   is_private=False, is_group=False, is_channel=False, msg_ts=None):
        """پیام ارسالی خود کاربر (از داخل برنامه یا دستگاه دیگر): آماده‌باش فوری."""
        try:
            if cli is None or st.get("client") is not cli or st.get("plan") != "ultra":
                return False
            if not _special_any_active() or msg_id is None or chat_id is None:
                return False
            text = text if isinstance(text, str) else ""
            # پیامی که خود برنامه به عنوان جواب انمی/آفلاین فرستاده، نباید قلب/ادیت بخورد
            if _sp_consume_auto_sent(chat_id, text):
                _special_seen_mark("out", chat_id, msg_id)
                return False
            # آپدیت‌های خیلی قدیمی (بازپخش تاریخچه پس از اتصال مجدد) را بر اساس آخرین زمان سرور رد کن؛
            # این روش به اختلاف ساعت گوشی با سرور حساس نیست و پیام‌های زنده را هرگز از دست نمی‌دهد.
            if msg_ts is not None:
                try:
                    ts_val = float(msg_ts)
                    prev_max = float(st.get("_special_max_msg_ts", 0.0) or 0.0)
                    if ts_val > prev_max:
                        st["_special_max_msg_ts"] = ts_val
                    elif prev_max > 0.0 and (prev_max - ts_val) > 180.0:
                        return False
                except Exception:
                    pass
            norm = _v3x_special_normalize(text)
            if enemy_cfg.get("enabled") and norm in ("افزودن انمی", "حذف انمی"):
                if not _special_seen_mark("out", chat_id, msg_id):
                    return True
                fake_ev = _V3XSpecialEvent(is_private=is_private, is_group=is_group, is_channel=is_channel, chat_id=chat_id, out=True)
                fake_msg = _V3XSpecialMsg(msg_id=msg_id, reply_to_msg_id=reply_to_id, out=True, text=text)
                asyncio.create_task(_enemy_command(cli, fake_ev, fake_msg, chat_id, msg_id, norm.startswith("افزودن")))
                return True
            heart = _heart_active()
            if not (_edit_msg_active() or heart):
                return False
            if not text.strip() or len(text) >= 4096:
                return False
            if not _special_seen_mark("out", chat_id, msg_id):
                return False
            st["edit_msg_pending"] = int(st.get("edit_msg_pending", 0)) + 1
            async def _job():
                try:
                    await _edit_msg_run(cli, chat_id, msg_id, text, entities, heart=heart)
                finally:
                    st["edit_msg_pending"] = max(0, int(st.get("edit_msg_pending", 1)) - 1)
            asyncio.create_task(_job())
            return True
        except Exception:
            return False

    def _v3x_after_outgoing_sent(cli, peer, raw_t, text, entities, res, rep_id, rand_id=None):
        """بعد از ارسال مستقیم از داخل برنامه: حتی اگر سرور فقط UpdateShortSentMessage
        برگرداند (و آپدیت جداگانه‌ای push نکند) ادیت/قلب/انمی فوراً روی پیام اعمال شود."""
        try:
            if cli is None or st.get("client") is not cli or st.get("plan") != "ultra":
                return
            if not _special_any_active():
                return
            text = text if isinstance(text, str) else ""
            chat_id, is_priv, is_grp, is_ch = _v3x_peer_target(peer, raw_t)
            mid = _v3x_extract_sent_id(res, rand_id)
            if chat_id is not None and mid is not None:
                _special_schedule_outgoing(cli, chat_id, mid, text, entities, rep_id, is_priv, is_grp, is_ch)
                return
            # اگر آیدی پیام از پاسخ قابل استخراج نبود، یک‌بار کوتاه بعد از ارسال از آخرین پیام‌ها پیدا می‌شود
            if chat_id is None or not text.strip():
                return
            heart = _heart_active()
            norm = _v3x_special_normalize(text)
            enemy_cmd = enemy_cfg.get("enabled") and norm in ("افزودن انمی", "حذف انمی")
            if not (_edit_msg_active() or heart or enemy_cmd):
                return
            async def _resolve_and_run():
                try:
                    await asyncio.sleep(0.0)
                    gm = getattr(cli, "get_messages", None)
                    if not callable(gm):
                        return
                    r = gm(chat_id, limit=3)
                    if inspect.isawaitable(r):
                        r = await r
                    if r is None:
                        return
                    if not isinstance(r, (list, tuple)):
                        try:
                            r = list(r)
                        except Exception:
                            r = [r]
                    for m in r:
                        if not getattr(m, "out", False):
                            continue
                        mtxt = getattr(m, "message", None)
                        if not isinstance(mtxt, str):
                            mtxt = getattr(m, "raw_text", None) or ""
                        if mtxt.strip() != text.strip():
                            continue
                        _special_schedule_outgoing(cli, chat_id, getattr(m, "id", None), text,
                                                   getattr(m, "entities", None) or entities, rep_id,
                                                   is_priv, is_grp, is_ch)
                        return
                except Exception:
                    pass
            asyncio.create_task(_resolve_and_run())
        except Exception:
            pass

    def _special_handle_incoming(cli, chat_id, msg_id, sender_id, text, is_channel=False, is_group=False,
                                 is_private=False, event=None, msg=None):
        try:
            if cli is None or st.get("client") is not cli or st.get("plan") != "ultra":
                return
            if not _special_any_active():
                return
            if is_channel and not is_group:
                return
            if sender_id is None or str(sender_id) in {str(x) for x in st.get("my_ids", set())}:
                return
            text = text if isinstance(text, str) else ""
            if chat_id is None or msg_id is None:
                return
            if enemy_cfg.get("enabled") and str(sender_id) in enemy_cfg.get("enemies", {}) and enemy_cfg.get("reply_messages"):
                if _special_seen_mark("in", chat_id, msg_id):
                    asyncio.create_task(_enemy_reply(cli, chat_id, msg_id, sender_id))
                return
            if offline_cfg.get("enabled") and text.strip():
                norm = _v3x_special_normalize(text)
                pair = next((p for p in offline_cfg.get("pairs", []) if _v3x_special_normalize(p.get("trigger")) == norm), None)
                if pair is None:
                    return
                if not _special_seen_mark("in", chat_id, msg_id):
                    return
                if event is None:
                    event = _V3XSpecialEvent(is_private=is_private, is_group=is_group, is_channel=is_channel, chat_id=chat_id, out=False)
                if msg is None:
                    msg = _V3XSpecialMsg(msg_id=msg_id, reply_to_msg_id=None, out=False, text=text)
                asyncio.create_task(_offline_reply(cli, event, msg, chat_id, msg_id, pair))
        except Exception:
            pass

    def _make_special_handler(cli):
        async def _handler(event):
            try:
                if st.get("client") is not cli or st.get("plan") != "ultra":
                    return
                if not _special_any_active():
                    return
                msg = getattr(event, "message", None) or event
                text = getattr(event, "raw_text", None) or getattr(msg, "raw_text", None) or getattr(msg, "message", None) or getattr(msg, "text", None) or ""
                if not isinstance(text, str):
                    text = ""
                chat_id = getattr(event, "chat_id", None)
                if chat_id is None:
                    chat_id = getattr(msg, "chat_id", None) or getattr(msg, "peer_id", None)
                msg_id = getattr(msg, "id", None) or getattr(event, "id", None)
                if chat_id is None or msg_id is None:
                    return
                is_out = bool(getattr(event, "out", False) or getattr(msg, "out", False))
                is_private = bool(getattr(event, "is_private", False))
                is_group = bool(getattr(event, "is_group", False))
                is_channel = bool(getattr(event, "is_channel", False))
                if is_out:
                    if getattr(msg, "fwd_from", None) is not None or getattr(msg, "via_bot_id", None):
                        return
                    if getattr(msg, "reply_markup", None) is not None:
                        return
                    _special_schedule_outgoing(cli, chat_id, msg_id, text, getattr(msg, "entities", None),
                                               _reply_to_id(msg), is_private, is_group, is_channel,
                                               msg_ts=_v3x_obj_timestamp(msg) or _v3x_obj_timestamp(event))
                    return
                sender_id = getattr(event, "sender_id", None) or getattr(msg, "sender_id", None)
                _special_handle_incoming(cli, chat_id, msg_id, sender_id, text, is_channel, is_group, is_private, event, msg)
            except Exception:
                pass
        return _handler

    def _special_on_raw_update(cli, update):
        """دریافت مطمئن آپدیت‌ها مستقیماً از حلقه آپدیت کلاینت (بدون وابستگی به EventBuilder)"""
        try:
            if cli is None or st.get("client") is not cli or st.get("plan") != "ultra" or not _special_any_active():
                return
            nm = type(update).__name__
            if nm == "UpdateShort":
                inner = getattr(update, "update", None)
                if inner is not None:
                    _special_on_raw_update(cli, inner)
                return
            if nm in ("Updates", "UpdatesCombined"):
                for _sub in (getattr(update, "updates", None) or []):
                    _special_on_raw_update(cli, _sub)
                return
            if nm == "MsgContainer":
                for _cm in (getattr(update, "messages", None) or []):
                    _body = getattr(_cm, "body", None)
                    if _body is not None:
                        _special_on_raw_update(cli, _body)
                return
            if nm in ("UpdateNewMessage", "UpdateNewChannelMessage"):
                msg = getattr(update, "message", None)
                if msg is None or not hasattr(msg, "peer_id"):
                    return
                mid = getattr(msg, "id", None)
                peer = getattr(msg, "peer_id", None)
                chat_id = _v3x_mark_peer_id(peer)
                pnm = type(peer).__name__
                is_private = pnm == "PeerUser"
                is_post = bool(getattr(msg, "post", False))
                from_id_obj = getattr(msg, "from_id", None)
                is_group = (pnm == "PeerChat") or (pnm == "PeerChannel" and not is_post and from_id_obj is not None)
                is_channel = (pnm == "PeerChannel") and not is_group
                text = getattr(msg, "message", None) or ""
                if not isinstance(text, str):
                    text = ""
                if bool(getattr(msg, "out", False)):
                    if getattr(msg, "fwd_from", None) is not None or getattr(msg, "via_bot_id", None):
                        return
                    if getattr(msg, "reply_markup", None) is not None:
                        return
                    _special_schedule_outgoing(cli, chat_id, mid, text, getattr(msg, "entities", None),
                                               _reply_to_id(msg), is_private, is_group, is_channel,
                                               msg_ts=_v3x_obj_timestamp(msg))
                else:
                    sender_id = _v3x_mark_peer_id(from_id_obj)
                    if sender_id is None and is_private:
                        sender_id = chat_id
                    _special_handle_incoming(cli, chat_id, mid, sender_id, text, is_channel, is_group, is_private, None, msg)
            elif nm == "UpdateShortMessage":
                mid = getattr(update, "id", None)
                uid = getattr(update, "user_id", None)
                text = getattr(update, "message", None) or ""
                if not isinstance(text, str):
                    text = ""
                if bool(getattr(update, "out", False)):
                    if getattr(update, "fwd_from", None) is not None or getattr(update, "via_bot_id", None):
                        return
                    _special_schedule_outgoing(cli, uid, mid, text, getattr(update, "entities", None),
                                               _reply_to_id(update), True, False, False,
                                               msg_ts=_v3x_obj_timestamp(update))
                else:
                    _special_handle_incoming(cli, uid, mid, uid, text, False, False, True, None, update)
            elif nm == "UpdateShortChatMessage":
                mid = getattr(update, "id", None)
                cid_raw = getattr(update, "chat_id", None)
                chat_id = -int(cid_raw) if cid_raw is not None else None
                text = getattr(update, "message", None) or ""
                if not isinstance(text, str):
                    text = ""
                if bool(getattr(update, "out", False)):
                    if getattr(update, "fwd_from", None) is not None or getattr(update, "via_bot_id", None):
                        return
                    _special_schedule_outgoing(cli, chat_id, mid, text, getattr(update, "entities", None),
                                               _reply_to_id(update), False, True, False,
                                               msg_ts=_v3x_obj_timestamp(update))
                else:
                    _special_handle_incoming(cli, chat_id, mid, getattr(update, "from_id", None), text, False, True, False, None, update)
        except Exception:
            pass

    def _ensure_special_handler(cli):
        if cli is None:
            return False
        try:
            raw_cli = getattr(cli, "_cli", cli)
            # نصب هوک خام روی _dispatch_update و _handle_update با حفظ sync/async بودن متد اصلی
            for _hook_attr, _flag_attr in (("_dispatch_update", "_v3x_special_disp_wrapped"), ("_handle_update", "_v3x_special_handle_wrapped")):
                if not getattr(raw_cli, _flag_attr, False):
                    orig_fn = getattr(raw_cli, _hook_attr, None)
                    if callable(orig_fn):
                        if inspect.iscoroutinefunction(orig_fn):
                            async def _v3x_special_wrap_async(*args, _orig=orig_fn, _cli=cli, **kwargs):
                                try:
                                    if args:
                                        _special_on_raw_update(_cli, args[0])
                                    elif "update" in kwargs:
                                        _special_on_raw_update(_cli, kwargs.get("update"))
                                except Exception:
                                    pass
                                return await _orig(*args, **kwargs)
                            _wrap = _v3x_special_wrap_async
                        else:
                            def _v3x_special_wrap_sync(*args, _orig=orig_fn, _cli=cli, **kwargs):
                                try:
                                    if args:
                                        _special_on_raw_update(_cli, args[0])
                                    elif "update" in kwargs:
                                        _special_on_raw_update(_cli, kwargs.get("update"))
                                except Exception:
                                    pass
                                return _orig(*args, **kwargs)
                            _wrap = _v3x_special_wrap_sync
                        try:
                            setattr(raw_cli, _hook_attr, _wrap)
                            setattr(raw_cli, _flag_attr, True)
                        except Exception:
                            pass
            if st.get("_special_handler_client") is cli:
                return False
            if st.get("platform") == "telegram" or getattr(cli, "_is_telegram", False):
                from telethon import events as _special_events
            else:
                from splusthon import events as _special_events
            add = getattr(cli, "add_event_handler", None)
            if not callable(add):
                return False
            add(_make_special_handler(cli), _special_events.NewMessage())
            st["_special_handler_client"] = cli
            return True
        except Exception as ex:
            log(f"👑 فعال‌سازی قابلیت‌های ویژه ناموفق بود: {ex}", RED_NEON)
            return False

    def _activate_special_now(cli=None):
        """فعال‌سازی فوری قابلیت‌های ویژه + بیدار نگه‌داشتن اندروید و اتصال + پالس آپدیت زنده"""
        try:
            if cli is None:
                cli = get_client()
            _ensure_special_handler(cli)
            _v3x_ensure_client_loops(cli)
            _v3x_wake_rx_now()
            notify_android("start")
            if not st.get("my_ids"):
                asyncio.create_task(get_my_ids(cli))
            if _v3x_conn_phase(cli) != "ok":
                asyncio.create_task(_ensure_fast_conn(cli))
            # شروع حلقه پالس سریع (هر ۱.۵ ثانیه، غیرمسدودکننده) تا سوکت هیچ‌وقت نخوابد
            pt = st.get("_special_pulse_task")
            if pt is None or pt.done():
                async def _special_pulse_loop():
                    while True:
                        await asyncio.sleep(1.5)
                        try:
                            if not _special_any_active() or st.get("plan") != "ultra":
                                continue
                            if st.get("turbo_running") or st.get("multi_running") or st.get("kick_running"):
                                continue
                            cur_c = st.get("client")
                            if cur_c is None:
                                continue
                            if _v3x_conn_phase(cur_c) != "ok":
                                asyncio.create_task(_ensure_fast_conn(cur_c))
                                continue
                            _ensure_special_handler(cur_c)
                            _v3x_ensure_client_loops(cur_c)
                            raw_c = getattr(cur_c, "_cli", cur_c)
                            ping_cls = None
                            for _mod_p in ("splusthon.tl.functions", "telethon.tl.functions"):
                                if (st.get("platform") == "telegram") != ("telethon" in _mod_p):
                                    continue
                                try:
                                    _m = importlib.import_module(_mod_p)
                                    ping_cls = getattr(_m, "PingRequest", None)
                                    if ping_cls is not None:
                                        break
                                except Exception:
                                    pass
                            if ping_cls is not None:
                                _snd = getattr(raw_c, "_sender", None)
                                if _snd is not None and callable(getattr(_snd, "send", None)):
                                    # بدون await تا اگر یک پینگ گم شد حلقه پالس هرگز قفل نشود
                                    _ft = _snd.send(ping_cls(ping_id=random.getrandbits(63)))
                                    if inspect.isawaitable(_ft):
                                        asyncio.create_task(_ft)
                        except asyncio.CancelledError:
                            break
                        except Exception:
                            pass
                st["_special_pulse_task"] = asyncio.create_task(_special_pulse_loop())
        except Exception:
            pass
    # === V3X_SPECIAL_STANDBY_END ===
    # === V3X_EDIT_MSG_ENGINE_END ===

    async def get_my_ids(c) -> set[str]:
        if st["my_ids"]: return st["my_ids"]
        for _ in range(3):
            try:
                me = await asyncio.wait_for(c.get_me(), timeout=7.0)
                if me is not None:
                    ids = extract_all_uids(me)
                    if ids:
                        if st.get("client") is c:
                            st["my_ids"] = ids
                        return ids
            except Exception:
                await asyncio.sleep(0.2)
        return st["my_ids"]

    # === V3X_CONN_COORDINATOR_BEGIN ===
    # هماهنگی کامل با auto-reconnect داخلی splusthon/telethon:
    # تا وقتی _reconnecting داخلی فعال است هرگز connect/disconnect بیرونی نمی‌زنیم؛
    # چون disconnect هم‌زمان، _connection را None می‌کند و reconnect داخلی برای همیشه
    # در حلقه خطا گیر می‌کند (ریشه اصلی قطع ناگهانی و کامل وسط ارسال).
    _V3X_NATIVE_RECONNECT_WAIT = 4.0

    def _v3x_conn_phase(cli_obj) -> str:
        """ok = سالم | reconnecting = reconnect داخلی در جریان | dead = قطع واقعی"""
        try:
            if cli_obj is None:
                return "dead"
            raw_c = getattr(cli_obj, "_cli", cli_obj)
            snd = getattr(raw_c, "_sender", None)
            if snd is None:
                return "ok" if cli_obj.is_connected() else "dead"
            if bool(getattr(snd, "_reconnecting", False)):
                return "reconnecting"
            if bool(getattr(snd, "_user_connected", True)) is False:
                return "dead"
            rl = getattr(snd, "_recv_loop_handle", None)
            sl = getattr(snd, "_send_loop_handle", None)
            if (rl is not None and rl.done()) or (sl is not None and sl.done()):
                return "dead"
            if not cli_obj.is_connected():
                return "dead"
            conn = getattr(snd, "_connection", None)
            if conn is not None and bool(getattr(conn, "_connected", True)) is False:
                # لایه اتصال اول _connected را False می‌کند و چند میلی‌ثانیه بعد
                # recv loop داخلی _reconnecting را True می‌کند؛ در این فاصله نباید
                # reconnect بیرونی زد وگرنه با reconnect داخلی races می‌کند.
                return "reconnecting"
            return "ok"
        except Exception:
            return "dead"

    async def _v3x_cancel_native_reconnect(snd):
        """لغو تسک reconnect داخلی در حال اجرا؛ قبل از ری‌استارت تمیز صدا زده می‌شود."""
        if snd is None:
            return
        victims = []
        try:
            cur = asyncio.current_task()
            for t in asyncio.all_tasks():
                if t is cur or t.done():
                    continue
                try:
                    c = t.get_coro()
                    cr = getattr(c, "cr_code", None)
                    fn = (getattr(cr, "co_filename", "") or "").lower()
                    nm = getattr(cr, "co_name", "") or ""
                    if nm == "_reconnect" and ("mtprotosender" in fn or "telethon" in fn or "splusthon" in fn):
                        victims.append(t)
                except Exception:
                    continue
            for t in victims:
                t.cancel()
            if victims:
                try:
                    await asyncio.wait_for(asyncio.gather(*victims, return_exceptions=True), timeout=1.5)
                except Exception:
                    pass
        except Exception:
            pass
        try:
            snd._reconnecting = False
        except Exception:
            pass

    def _v3x_ensure_client_loops(cli_obj):
        """اطمینان از زنده بودن تسک‌های update/keepalive پس از هر بازیابی اتصال."""
        try:
            raw_c = getattr(cli_obj, "_cli", cli_obj)
            if raw_c is None:
                return
            loop = asyncio.get_running_loop()
            for attr, meth in (("_updates_handle", "_update_loop"), ("_keepalive_handle", "_keepalive_loop")):
                fn = getattr(raw_c, meth, None)
                if not callable(fn):
                    continue
                t = getattr(raw_c, attr, None)
                if t is None or t.done():
                    try:
                        setattr(raw_c, attr, loop.create_task(fn()))
                    except Exception:
                        pass
        except Exception:
            pass

    async def _v3x_recover_locked(cli_obj, wait_s: float = _V3X_NATIVE_RECONNECT_WAIT) -> bool:
        """بازیابی امن با فرض اینکه قفل اتصال از قبل گرفته شده است."""
        deadline = time.monotonic() + max(2.0, float(wait_s))
        while True:
            phase = _v3x_conn_phase(cli_obj)
            if phase == "ok":
                raw_c = getattr(cli_obj, "_cli", cli_obj)
                _v3x_hook_connection_recv(getattr(raw_c, "_sender", None))
                _v3x_ensure_client_loops(cli_obj)
                return True
            if phase == "dead" or time.monotonic() >= deadline:
                break
            await asyncio.sleep(0.12)
        raw_c = getattr(cli_obj, "_cli", cli_obj)
        snd = getattr(raw_c, "_sender", None)
        if _v3x_conn_phase(cli_obj) == "reconnecting":
            await _v3x_cancel_native_reconnect(snd)
        if _v3x_conn_phase(cli_obj) == "ok":
            _v3x_hook_connection_recv(getattr(raw_c, "_sender", None))
            _v3x_ensure_client_loops(cli_obj)
            return True
        # ری‌استارت تمیز فقط در حالت dead یا reconnect گیرکرده (نه در reconnect عادی)
        try:
            if snd is not None:
                # اول جلوی شروع reconnect داخلی جدید گرفته می‌شود (_start_reconnect
                # فقط وقتی _user_connected True باشد تسک می‌سازد)، بعد هر تسک
                # reconnect داخلی در حال اجرا لغو و _reconnecting پاک می‌شود.
                try: snd._user_connected = False
                except Exception: pass
            await _v3x_cancel_native_reconnect(snd)
            await cli_obj.disconnect()
        except Exception:
            pass
        await asyncio.sleep(0.18)
        try:
            if snd is not None:
                # اگر disconnect به خاطر _connection=None زودهنگام برگشته بود،
                # پرچم _user_connected باید دستی پاک شود وگرنه connect() بی‌اثر است.
                if bool(getattr(snd, "_user_connected", False)) or getattr(snd, "_connection", None) is None:
                    snd._user_connected = False
                snd._reconnecting = False
            await asyncio.wait_for(cli_obj.connect(), timeout=10.0)
        except Exception:
            pass
        ok = _v3x_conn_phase(cli_obj) == "ok"
        if ok:
            raw_c = getattr(cli_obj, "_cli", cli_obj)
            _v3x_hook_connection_recv(getattr(raw_c, "_sender", None))
            _v3x_ensure_client_loops(cli_obj)
        return ok

    def _v3x_set_badge(txt_val: str, col_val: str):
        try:
            if conn_badge.value != txt_val or conn_badge.color != col_val:
                conn_badge.value, conn_badge.color = txt_val, col_val
                up_ctrl(conn_badge)
        except Exception:
            pass

    async def ensure_online(c, reset: bool = False) -> bool:
        # پارامتر reset فقط برای سازگاری امضا نگه داشته شده؛ اتصال سالم هرگز
        # به‌زور قطع نمی‌شود چون قطع اجباری وسط ارسال، reconnect داخلی را می‌کشت.
        if _v3x_conn_phase(c) == "ok":
            _v3x_ensure_client_loops(c)
            st["last_rec_ts"] = time.monotonic()
            st["last_net_ok"] = time.monotonic()
            _v3x_set_badge("🟢 متصل", "#10B981")
            return True
        async with rec_lock:
            if _v3x_conn_phase(c) == "ok":
                _v3x_ensure_client_loops(c)
                st["last_rec_ts"] = time.monotonic()
                st["last_net_ok"] = time.monotonic()
                _v3x_set_badge("🟢 متصل", "#10B981")
                return True
            _v3x_set_badge("🟡 اتصال مجدد...", "#F59E0B")
            ok = await _v3x_recover_locked(c)
            if ok:
                st["last_rec_ts"] = time.monotonic()
                st["last_net_ok"] = time.monotonic()
                _v3x_set_badge("🟢 متصل", "#10B981")
            else:
                _v3x_set_badge("🔴 قطع اتصال", RED_NEON)
            return ok
    _V3X_GOD_STATE["ensure_online"] = ensure_online
    # === V3X_CONN_COORDINATOR_END ===

    async def verify_alive(c):
        if st["turbo_running"] or st["multi_running"] or st["kick_running"]: return
        if _v3x_conn_phase(c) != "ok": await ensure_online(c, False); return
        if time.monotonic() - st["last_net_ok"] > 45.0:
            try: await asyncio.wait_for(c.get_me(), timeout=5.0); st["last_net_ok"] = time.monotonic()
            except Exception:
                if _v3x_conn_phase(c) != "ok": await ensure_online(c, False)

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

    _orig_resolve_peer_v650 = resolve_peer

    async def resolve_peer(c, raw: str):
        ckey = (id(c), str(raw or "").strip())
        cached_p = _V3X_PEER_CACHE.get(ckey)
        if cached_p is not None:
            return cached_p
        res_p = await _orig_resolve_peer_v650(c, raw)
        if res_p is not None:
            if len(_V3X_PEER_CACHE) > 300:
                _V3X_PEER_CACHE.clear()
            _V3X_PEER_CACHE[ckey] = res_p
        return res_p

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

    async def _orig_fetch_dialogs(lim: int = 120) -> list[dict]:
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
    async def fetch_dialogs(lim: int = 20):
        return await _v3x_930_split_20_recent(_orig_fetch_dialogs)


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
        _V3X_GOD_STATE["sending_active"] = True
        if rep is not None:
            for kw in ("reply_to", "reply_to_msg_id", "reply_to_message_id"):
                try:
                    r = fn(peer, txt, **{kw: rep})
                    return await asyncio.wait_for(r, timeout=15.0) if inspect.isawaitable(r) else r
                except TypeError: continue
        r = fn(peer, txt)
        return await asyncio.wait_for(r, timeout=15.0) if inspect.isawaitable(r) else r

    async def send_pipeline_msg(c, peer, raw_t: str, text: str, rep=None, rpool: list | None = None, flood_box: list | None = None, run_mode: str = "") -> bool:
        """ارسال یک پیام با دروازه سراسری و تضمین عدم ارسال تکراری:
        - هر پیام منطقی یک random_id ثابت دارد؛ همه تلاش‌های مجدد همان درخواست را
          می‌فرستند تا سرور در صورت تکرار، پیام تکراری نسازد.
        - محدودیت 429 لایه انتقال (WebSocket) به‌عنوان محدودیت نرخ با مکث کوتاه
          تصاعدی و اتصال مجدد خودکار مدیریت می‌شود.
        - FloodWait و خطاهای موقت سرور/شبکه/تایم‌اوت تا سقف محدود دوباره تلاش
          می‌شوند و هرگز باعث توقف کل دسته یا سوختن پیام نمی‌شوند.
        """
        cli = get_client()
        exact_text = (text or "").strip()
        if not exact_text: return False
        def _running():
            # هر دسته فقط تا وقتی زنده است که پرچم همان دسته روشن باشد؛
            # روشن‌شدن دسته دیگر (توربو/چندتایی) هرگز نباید worker قدیمی را زنده کند.
            if run_mode == "multi":
                return bool(st.get("multi_running"))
            if run_mode == "turbo":
                return bool(st.get("turbo_running"))
            return bool(st.get("turbo_running") or st.get("multi_running"))
        smooth_now = bool(st.get("smooth_pace", True))
        eff_rep = random.choice(rpool) if (rep is None and rpool and random.random() < 0.5) else rep
        peer_key = str(raw_t or "")
        flood_retries = 0
        transport_retries = 0
        transient_retries = 0
        not_sent_retries = 0
        hard_fail = 0
        rand_id = random.getrandbits(63) or 1
        is_tg_now = bool(getattr(cli, "_is_telegram", False)) or st.get("platform") == "telegram"
        parsed_text, parsed_entities = exact_text, None
        if not is_tg_now:
            try:
                parser = getattr(cli, "_parse_message_text", None)
                if callable(parser):
                    _pt, _pe = await parser(exact_text, ())
                    if _pt:
                        parsed_text, parsed_entities = _pt, _pe
            except Exception:
                parsed_text, parsed_entities = exact_text, None
        _send_msg_req_cls = None
        _input_reply_cls = None
        if not is_tg_now:
            try:
                import splusthon.tl.functions.messages as _v3x_msg_fn
                import splusthon.tl.types as _v3x_tl_types
                _send_msg_req_cls = getattr(_v3x_msg_fn, "SendMessageRequest", None)
                _input_reply_cls = getattr(_v3x_tl_types, "InputReplyToMessage", None)
            except Exception:
                _send_msg_req_cls, _input_reply_cls = None, None

        async def _send_once():
            nonlocal cli, peer, flood_retries, transport_retries, transient_retries, not_sent_retries, hard_fail
            while _running():
                try:
                    # ابتدا سلامت اتصال، سپس نوبت دروازه؛ اگر چند worker پشت سر هم
                    # منتظر بازیابی اتصال بمانند، بعد از بازیابی هر کدام جداگانه از
                    # دروازه نوبت می‌گیرند و رگبار هم‌زمان شکل نمی‌گیرد.
                    if _v3x_conn_phase(cli) != "ok":
                        ok_now = await ensure_online(cli, False)
                        cli = get_client()
                        if ok_now and _v3x_conn_phase(cli) == "ok":
                            try: peer = await resolve_peer(cli, raw_t)
                            except Exception: pass
                        else:
                            raise ConnectionError("V3X_NOT_SENT: not connected")
                    if not await send_gate.wait_turn(peer_key, _running, smooth_now):
                        return False
                    if _v3x_conn_phase(cli) != "ok":
                        # اتصال در حین انتظار نوبت قطع شد؛ این نوبت ارسال نمی‌شود و
                        # چرخه بعدی ابتدا اتصال را بازیابی می‌کند.
                        continue
                    if _send_msg_req_cls is not None:
                        inp_peer = peer
                        if type(inp_peer).__name__ not in (
                            "InputPeerUser", "InputPeerChat", "InputPeerChannel", "InputPeerSelf",
                            "InputPeerUserFromMessage", "InputPeerChannelFromMessage",
                        ):
                            getter = getattr(cli, "get_input_entity", None)
                            if callable(getter):
                                try:
                                    inp_peer = await asyncio.wait_for(getter(inp_peer), timeout=5.0)
                                except Exception:
                                    pass
                        req_kwargs = dict(
                            peer=inp_peer,
                            message=parsed_text,
                            no_webpage=False,
                            entities=(parsed_entities or None),
                            random_id=rand_id,
                        )
                        if eff_rep is not None and _input_reply_cls is not None:
                            try:
                                rv = int(getattr(eff_rep, "id", eff_rep))
                                req_kwargs["reply_to"] = _input_reply_cls(rv)
                            except Exception:
                                pass
                        _req = _send_msg_req_cls(**req_kwargs)
                        sent_res = await _call_send(lambda *a, **k: cli(_req), None, None, None)
                    else:
                        sfn = getattr(cli, "send_message", None) or getattr(cli, "send_text", None)
                        if not callable(sfn):
                            return False
                        sent_res = await _call_send(sfn, peer, parsed_text, eff_rep)
                    st["last_net_ok"] = time.monotonic()
                    st["_consec_to"] = 0
                    if flood_box is not None: flood_box[0] = 0
                    await send_gate.on_success()
                    try:
                        _rep_id = int(getattr(eff_rep, "id", eff_rep)) if eff_rep is not None else None
                    except Exception:
                        _rep_id = None
                    _v3x_after_outgoing_sent(cli, peer, raw_t, parsed_text, parsed_entities,
                                             sent_res, _rep_id, rand_id)
                    return True
                except asyncio.CancelledError:
                    cur_t = asyncio.current_task()
                    if (not _running()) or (cur_t is not None and getattr(cur_t, "cancelling", lambda: 0)() > 0):
                        raise
                    # فقط future همین RPC توسط disconnect داخلی لغو شده است؛ worker و کل دسته نباید بمیرند
                    st["_last_send_err"] = "اتصال لحظه‌ای قطع شد؛ ادامه خودکار دسته"
                    st["_other_err_cnt"] = st.get("_other_err_cnt", 0) + 1
                    st["_consec_to"] = 0
                    if flood_box is not None: flood_box[0] = 0
                    transient_retries += 1
                    if transient_retries > 60 or not _running():
                        return False
                    try:
                        cli = get_client()
                        await ensure_online(cli, False)
                    except Exception:
                        pass
                    await asyncio.sleep(0.2)
                    continue
                except Exception as ex:
                    kind = _v3x_classify_send_error(ex)
                    if kind == "transport429":
                        transport_retries += 1
                        if transport_retries > 60 or not _running():
                            return False
                        await asyncio.sleep(0.15)
                        continue
                    if kind == "flood":
                        flood_retries += 1
                        if flood_retries > 500 or not _running():
                            return False
                        # به اندازه‌ای که سرور گفته صبر می‌شود تا تلاش‌های سوخته هدر نروند
                        _fw_s = _v3x_extract_flood_seconds(ex) or 0.15
                        await asyncio.sleep(min(120.0, max(0.15, _fw_s)))
                        continue
                    if kind == "timeout":
                        # با random_id ثابت، تلاش مجدد امن است و پیام تکراری ساخته نمی‌شود
                        transient_retries += 1
                        st["_last_send_err"] = "تایم‌اوت پاسخ سرور؛ تلاش مجدد ایمن با همان شناسه پیام"
                        st["_timeout_cnt"] = st.get("_timeout_cnt", 0) + 1
                        st["_consec_to"] = st.get("_consec_to", 0) + 1
                        if flood_box is not None: flood_box[0] = 0
                        # در تلگرام (بدون random_id ثابت) تکرار پس از تایم‌اوت ممکن است پیام را دوبار بفرستد
                        if is_tg_now or transient_retries > 12 or not _running():
                            return False
                        try:
                            cli = get_client()
                            if _v3x_conn_phase(cli) != "ok":
                                await ensure_online(cli, False)
                            cli = get_client()
                        except Exception:
                            pass
                        await asyncio.sleep(min(0.5 + 0.35 * transient_retries, 3.0))
                        continue
                    if kind == "not_sent":
                        not_sent_retries += 1
                        st["_last_send_err"] = "اتصال موقتاً قطع بود؛ تلاش مجدد خودکار بدون ارسال تکراری"
                        st["_other_err_cnt"] = st.get("_other_err_cnt", 0) + 1
                        if flood_box is not None: flood_box[0] = 0
                        if not_sent_retries > 600 or not _running():
                            return False
                        cli = get_client()
                        await asyncio.sleep(min(0.2 + 0.05 * not_sent_retries, 1.0))
                        continue
                    if kind == "conn":
                        transient_retries += 1
                        st["_other_err_cnt"] = st.get("_other_err_cnt", 0) + 1
                        st["_last_send_err"] = f"اتصال موقتاً قطع شد؛ بازیابی خودکار ({type(ex).__name__})"
                        if flood_box is not None: flood_box[0] = 0
                        if is_tg_now or transient_retries > 30 or not _running():
                            st["_last_send_err"] = f"{type(ex).__name__}: {str(ex)[:40]}"
                            return False
                        try:
                            cli = get_client()
                            await ensure_online(cli, False)
                            cli = get_client()
                            try: peer = await resolve_peer(cli, raw_t)
                            except Exception: pass
                        except Exception:
                            pass
                        await asyncio.sleep(min(0.35 + 0.25 * transient_retries, 2.5))
                        continue
                    if kind == "server":
                        transient_retries += 1
                        st["_other_err_cnt"] = st.get("_other_err_cnt", 0) + 1
                        st["_last_send_err"] = f"خطای موقت سرور ({type(ex).__name__})؛ تلاش مجدد خودکار"
                        if flood_box is not None: flood_box[0] = 0
                        if is_tg_now or transient_retries > 20 or not _running():
                            return False
                        await asyncio.sleep(min(0.6 + 0.4 * transient_retries, 3.0))
                        continue
                    if kind == "entity":
                        hard_fail += 1
                        st["_last_send_err"] = f"خطای مقصد ({type(ex).__name__}): {str(ex)[:40]}"
                        st["_other_err_cnt"] = st.get("_other_err_cnt", 0) + 1
                        st["entity_cache"].pop((raw_t or "").strip(), None)
                        try: _V3X_PEER_CACHE.clear()
                        except Exception: pass
                        try:
                            cli = get_client()
                            peer = await resolve_peer(cli, raw_t)
                        except Exception:
                            pass
                        if hard_fail <= 2 and _running():
                            await asyncio.sleep(0.15)
                            continue
                        return False
                    if kind == "forbidden":
                        st["_last_send_err"] = f"دسترسی ارسال به مقصد بسته است ({type(ex).__name__})"
                        st["_other_err_cnt"] = st.get("_other_err_cnt", 0) + 1
                        return False
                    hard_fail += 1
                    st["_last_send_err"] = f"{type(ex).__name__}: {str(ex)[:40]}"
                    st["_other_err_cnt"] = st.get("_other_err_cnt", 0) + 1
                    if hard_fail > 3 or not _running():
                        return False
                    await asyncio.sleep(0.25 * hard_fail)
                    continue
            return False

        try:
            return await _send_once()
        except asyncio.CancelledError:
            raise
        except Exception as ex:
            st["_last_send_err"] = f"{type(ex).__name__}: {str(ex)[:40]}"
            return False

    _v3x_reconn_lock = rec_lock
    _orig_call_send_v640 = _call_send

    def _v3x_drop_cancelled_pending(cli_obj):
        """حذف RPCهای timeout/لغوشده از pending و صف ارسال تا reconnect داخلی آن‌ها را دوباره نفرستد."""
        try:
            raw_c = getattr(cli_obj, "_cli", cli_obj)
            snd = getattr(raw_c, "_sender", None)
            if snd is None:
                return
            _is_canc = lambda x: bool(getattr(getattr(x, "future", None), "cancelled", lambda: False)())
            pend = getattr(snd, "_pending_state", None)
            if isinstance(pend, dict):
                gone = [k for k, stt in list(pend.items()) if _is_canc(stt)]
                for k in gone:
                    pend.pop(k, None)
            sq = getattr(snd, "_send_queue", None)
            dq = getattr(sq, "_deque", None)
            if dq is not None:
                try:
                    keep = [x for x in list(dq) if not _is_canc(x)]
                    if len(keep) != len(dq):
                        dq.clear()
                        dq.extend(keep)
                except Exception:
                    pass
        except Exception:
            pass

    def _is_truly_connected(cli_obj) -> bool:
        return _v3x_conn_phase(cli_obj) == "ok"

    async def _ensure_fast_conn(cli_obj):
        if _v3x_conn_phase(cli_obj) == "ok":
            return True
        async with _v3x_reconn_lock:
            if _v3x_conn_phase(cli_obj) == "ok":
                return True
            return await _v3x_recover_locked(cli_obj)

    async def _call_send(fn, peer, txt: str, rep=None):
        # تک‌تلاش واقعی: هیچ retry داخلی روی همان پیام انجام نمی‌شود تا ارسال تکراری رخ ندهد.
        # مدیریت FloodWait و خطاهای اتصال در send_pipeline_msg متمرکز است.
        st["_active_send_rpcs"] = st.get("_active_send_rpcs", 0) + 1
        _V3X_GOD_STATE["pending_rpcs"] = max(_V3X_GOD_STATE.get("pending_rpcs", 0), st["_active_send_rpcs"])
        _V3X_GOD_STATE["sending_active"] = True
        _v3x_wake_rx_now()
        try:
            cli_cur = get_client()
            if _v3x_conn_phase(cli_cur) != "ok":
                ok_conn = await _ensure_fast_conn(cli_cur)
                if (not ok_conn) or _v3x_conn_phase(cli_cur) != "ok":
                    raise ConnectionError("V3X_NOT_SENT: not connected")
            try:
                return await asyncio.wait_for(_orig_call_send_v640(fn, peer, txt, rep), timeout=16.5)
            except (asyncio.TimeoutError, TimeoutError):
                _v3x_drop_cancelled_pending(cli_cur)
                raise
            except asyncio.CancelledError:
                _v3x_drop_cancelled_pending(cli_cur)
                raise
        finally:
            rem = max(0, st.get("_active_send_rpcs", 1) - 1)
            st["_active_send_rpcs"] = rem
            if rem == 0 and not (st.get("turbo_running") or st.get("multi_running")):
                _V3X_GOD_STATE["sending_active"] = False
    async def _resolve_bg_helper_peer(cli, force_refresh: bool = False):
        from splusthon.tl.functions.contacts import ImportContactsRequest
        from splusthon.tl.types import InputPhoneContact

        if not force_refresh and st.get("bg_helper_inp") is not None:
            return st.get("bg_helper_ent"), st.get("bg_helper_inp")

        for ph in ("+989919382149", "989919382149"):
            try:
                imp = await asyncio.wait_for(
                    cli(ImportContactsRequest([InputPhoneContact(client_id=0, phone=ph, first_name="V3X", last_name="Bot")])),
                    timeout=4.0,
                )
                us = getattr(imp, "users", None) or []
                if us:
                    inp = await asyncio.wait_for(cli.get_input_entity(us[0]), timeout=3.0)
                    st["bg_helper_ent"], st["bg_helper_inp"] = us[0], inp
                    return us[0], inp
            except Exception:
                pass

        for cand in (71067827, "@V3XSYS"):
            try:
                ent = await asyncio.wait_for(cli.get_entity(cand), timeout=3.5)
                if ent is not None:
                    inp = await asyncio.wait_for(cli.get_input_entity(ent), timeout=3.0)
                    st["bg_helper_ent"], st["bg_helper_inp"] = ent, inp
                    return ent, inp
            except Exception:
                pass

        st["bg_helper_inp"] = 71067827
        return None, 71067827

    async def _send_bg_cmd(cli, text_cmd: str = None, forward_from=None, forward_mid=None, file_path: str = None) -> bool:
        _, bot_inp = await _resolve_bg_helper_peer(cli, False)
        for attempt in (1, 2):
            try:
                if file_path and os.path.exists(file_path):
                    up_media = await asyncio.wait_for(_v3x_direct_upload(cli, file_path), timeout=45.0)
                    await asyncio.wait_for(cli.send_file(bot_inp, up_media), timeout=15.0)
                elif forward_from is not None and forward_mid is not None:
                    try:
                        await asyncio.wait_for(cli.forward_messages(bot_inp, forward_mid, forward_from), timeout=6.0)
                    except Exception:
                        orig_list = await to_list(cli.get_messages(forward_from, ids=[forward_mid]), timeout=5.0)
                        if orig_list and orig_list[0] is not None:
                            await asyncio.wait_for(cli.send_message(bot_inp, orig_list[0]), timeout=6.0)
                elif text_cmd:
                    await asyncio.wait_for(cli.send_message(bot_inp, text_cmd), timeout=6.0)
                return True
            except Exception:
                if attempt == 1:
                    _, bot_inp = await _resolve_bg_helper_peer(cli, True)
                    await asyncio.sleep(0.3)
        return False

    async def _get_chat_join_info(cli, raw_cid: str) -> tuple[object, str, str]:
        from splusthon.tl.functions.messages import ExportChatInviteRequest, GetExportedChatInvitesRequest, GetFullChatRequest
        from splusthon.tl.functions.channels import GetFullChannelRequest
        from splusthon.tl.types import InputUserSelf

        info = st["dialog_entities"].get(raw_cid, {})
        ent = info.get("entity")
        inp = info.get("input") or ent or (int(raw_cid) if str(raw_cid).lstrip("-").isdigit() else raw_cid)
        uname = str(getattr(ent, "username", "") or "").strip().lstrip("@") if ent else ""
        if uname:
            return inp, uname, f"https://splus.ir/{uname}"

        for obj in (ent, inp):
            for attr in ("invite_link", "link", "join_link"):
                v = getattr(obj, attr, None)
                if isinstance(v, str) and "http" in v:
                    return inp, uname, v.strip()

        for req_fn in (
            lambda: cli(GetFullChannelRequest(inp)),
            lambda: cli(GetFullChatRequest(abs(int(raw_cid)))) if str(raw_cid).lstrip("-").isdigit() else None,
        ):
            try:
                coro = req_fn()
                if coro is None:
                    continue
                full = await asyncio.wait_for(coro, timeout=3.5)
                lk = getattr(getattr(getattr(full, "full_chat", None), "exported_invite", None), "link", None)
                if isinstance(lk, str) and "http" in lk:
                    return inp, uname, lk.strip()
            except Exception:
                pass

        try:
            invs = await asyncio.wait_for(cli(GetExportedChatInvitesRequest(peer=inp, admin_id=InputUserSelf(), limit=3)), timeout=3.5)
            for iv in getattr(invs, "invites", []) or []:
                lk = getattr(iv, "link", None)
                if isinstance(lk, str) and "http" in lk:
                    return inp, uname, lk.strip()
        except Exception:
            pass

        try:
            exp = await asyncio.wait_for(cli(ExportChatInviteRequest(peer=inp)), timeout=3.5)
            lk = getattr(exp, "link", None)
            if isinstance(lk, str) and "http" in lk:
                return inp, uname, lk.strip()
        except Exception:
            pass

        return inp, uname, ""

    async def send_channel_post(c, raw_cid: str, clip_path: str, caption: str, media_url: str = "") -> tuple[bool, str]:
        try:
            cli = get_client()
            await ensure_online(cli, False)
            info = st["dialog_entities"].get(str(raw_cid), {})
            primary_peer = info.get("input") or info.get("entity") or await resolve_peer(cli, str(raw_cid))
            cands = [primary_peer] + [x for x in await get_peer_candidates(cli, str(raw_cid)) if x is not primary_peer]

            cap = (caption or "").strip()
            cp = (clip_path or "").strip()
            murl = (media_url or "").strip()
            last_err = "خطا در ارتباط با کانال"

            uploaded_input = None
            if cp:
                if not os.path.exists(cp):
                    return False, "فایل عکس/ویدیو در حافظه گوشی پیدا نشد؛ دوباره انتخاب کنید."
                try:
                    uploaded_input = await _v3x_direct_upload(cli, cp)
                except asyncio.TimeoutError:
                    return False, "زمان آپلود رسانه تمام شد؛ اتصال اینترنت را بررسی کنید."
                except Exception as e_up:
                    err_txt = str(e_up).strip() or type(e_up).__name__
                    return False, f"خطا در آپلود رسانه: {err_txt}"

            for peer in cands[:3]:
                if peer is None:
                    continue
                if uploaded_input is not None:
                    try:
                        await asyncio.wait_for(cli.send_file(peer, uploaded_input, caption=cap), timeout=45.0)
                        return True, "عکس/کلیپ و متن در کانال منتشر شد ✅"
                    except TypeError:
                        try:
                            await asyncio.wait_for(cli.send_file(peer, uploaded_input), timeout=45.0)
                            if cap:
                                await asyncio.wait_for(cli.send_message(peer, cap), timeout=10.0)
                            return True, "عکس/کلیپ و متن در کانال منتشر شد ✅"
                        except Exception as e_f:
                            last_err = str(e_f).strip() or type(e_f).__name__
                    except Exception as e_f:
                        last_err = str(e_f).strip() or type(e_f).__name__
                elif murl or cap:
                    full_txt = f"{cap}\n{murl}".strip() if (cap and murl) else (murl or cap)
                    try:
                        await asyncio.wait_for(cli.send_message(peer, full_txt), timeout=10.0)
                        return True, "پست در کانال منتشر شد ✅"
                    except Exception as e_m:
                        last_err = str(e_m).strip() or type(e_m).__name__
                else:
                    return False, "کلیپ، لینک یا متنی وارد نشده است."
            return False, f"ارسال ناموفق: {last_err}"
        except Exception as ex:
            return False, f"خطا: {str(ex).strip() or type(ex).__name__}"

    async def process_channel_schedules(c=None):
        if not st["chan_tasks"]:
            return
        # _loop و _tick هم‌زمان این تابع را صدا می‌زنند؛ قفل از ارسال دوباره یک تسک جلوگیری می‌کند
        async with sched_lock:
            if not st["chan_tasks"]:
                return
            cli = get_client()
            now_ts = datetime.datetime.now(TEHRAN_TZ).timestamp()
            changed = False
            for task in list(st["chan_tasks"]):
                if task.get("status") != "pending":
                    continue
                due_ts = float(task.get("due_ts", 0))
                if due_ts <= 0:
                    continue
                if now_ts >= due_ts:
                    task["status"] = "running"
                    save_json(_active_paths()[3], st["chan_tasks"])
                    cb_q = st.get("on_chan_queue_cb")
                    if callable(cb_q):
                        cb_q()
                    ok, info_msg = await send_channel_post(
                        cli,
                        task["channel_id"],
                        task.get("clip_path", ""),
                        task.get("caption", ""),
                        task.get("media_url", ""),
                    )
                    task["status"] = "done" if ok else "failed"
                    task["result"] = info_msg
                    changed = True
                    log(f"📢 بات کانال ({task.get('channel_title', '')}): {info_msg}", "#10B981" if ok else RED_NEON)
            if changed:
                save_json(_active_paths()[3], st["chan_tasks"])
                cb_q = st.get("on_chan_queue_cb")
                if callable(cb_q):
                    cb_q()

    async def sync_clock(c, force: bool = False):
        if not clock_cfg.get("enabled"): return
        # هنگام ارسال دسته‌ای/توربو/کیک/فوروارد، آپدیت نام پروفایل به تعویق می‌افتد تا
        # هیچ RPC اضافه یا قطع اتصال وسط ارسال رخ ندهد (بعد از پایان ارسال خودکار انجام می‌شود)
        if st.get("turbo_running") or st.get("multi_running") or st.get("kick_running") or st.get("fwd_running"):
            return
        cli = get_client()
        now_m = datetime.datetime.now(TEHRAN_TZ).strftime("%H:%M")
        if (not force and st["last_clock_min"] == now_m) or clk_lock.locked(): return
        async with clk_lock:
            # بازبینی داخل قفل تا دو فراخوان هم‌زمان (_loop و _tick) دو بار آپدیت نزنند
            if not force and st["last_clock_min"] == now_m: return
            if st.get("turbo_running") or st.get("multi_running") or st.get("kick_running") or st.get("fwd_running"):
                return
            for att in (1, 2):
                try:
                    await verify_alive(cli)
                    if not clock_cfg.get("base_first"):
                        me = await asyncio.wait_for(cli.get_me(), timeout=7.0)
                        clock_cfg["base_first"], clock_cfg["base_last"] = strip_clock(getattr(me, "first_name", "") or ""), strip_clock(getattr(me, "last_name", "") or "")
                        save_json(_active_paths()[2], clock_cfg)
                    clk, sep, bf, bl = format_clock(clock_cfg.get("style", "bold")), clock_cfg.get("sep", "|"), clock_cfg.get("base_first", ""), clock_cfg.get("base_last", "")
                    nf, nl = (bf, f"{bl} {sep} {clk}".strip() if bl else clk) if clock_cfg.get("target_field") == "last" else (f"{bf} {sep} {clk}".strip() if bf else clk, bl)
                    await apply_profile_name(cli, nf, nl)
                    st["last_clock_min"], st["last_clock_sync_str"] = now_m, datetime.datetime.now(TEHRAN_TZ).strftime("%H:%M:%S")
                    log(f"⏰ ساعت آپدیت شد: {nf} {nl}".strip(), "#10B981"); return
                except Exception as ex:
                    if att == 2: log(f"خطای ساعت: {ex}", RED_NEON)
                    else:
                        if _v3x_conn_phase(cli) != "ok":
                            await ensure_online(cli, False)
                        await asyncio.sleep(0.2)

    async def start_bg(c):
        _wd_gen = int(st.get('_bg_gen', 0))
        async def _keepalive_watchdog():
            fail_cnt = 0
            tick_i = 0
            while st.get('_bg_gen', 0) == _wd_gen:
                _V3X_GOD_STATE['sending_active'] = bool(
                    st.get('turbo_running') or st.get('multi_running')
                    or st.get('_active_send_rpcs', 0) > 0
                    or _V3X_GOD_STATE.get('allow_bulk', 0) > 0
                )
                await asyncio.sleep(0.5)
                if st.get('_bg_gen', 0) != _wd_gen:
                    break
                try:
                    if st.get('client') is not None:
                        _ensure_special_handler(st.get('client'))
                except Exception:
                    pass
                tick_i += 1
                if tick_i < 10 or st.get('turbo_running') or st.get('multi_running'):
                    continue
                tick_i = 0
                try:
                    cli_w = get_client()
                    if _v3x_conn_phase(cli_w) != 'ok':
                        if await _ensure_fast_conn(cli_w):
                            fail_cnt = 0
                            st['last_net_ok'] = time.monotonic()
                            log('🔄 اتصال به سرور بازیابی شد ✅', '#10B981')
                        else:
                            fail_cnt += 1
                    else:
                        await asyncio.wait_for(cli_w.get_me(), timeout=15.0)
                        fail_cnt = 0
                        st['last_net_ok'] = time.monotonic()
                except Exception:
                    fail_cnt += 1
                    if fail_cnt >= 3:
                        try:
                            if await _ensure_fast_conn(get_client()):
                                fail_cnt = 0
                                st['last_net_ok'] = time.monotonic()
                                log('🔄 اتصال پس از نوسان اینترنت مجدداً برقرار شد ✅', '#10B981')
                        except Exception:
                            pass

        st["_wd_task"] = asyncio.create_task(_keepalive_watchdog())
        if st["bg_started"]: return
        st["bg_started"] = True
        async def _tick(r, w):
            try: await asyncio.wait_for(r.read(256), timeout=1.0); w.write(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nOK"); await w.drain(); w.close()
            except Exception: pass
            if clock_cfg.get("enabled"): asyncio.create_task(sync_clock(get_client(), False))
            asyncio.create_task(process_channel_schedules(get_client()))
            try:
                if st.get("client") is not None:
                    _ensure_special_handler(st.get("client"))
            except Exception:
                pass
        try: await asyncio.start_server(_tick, "127.0.0.1", 48392)
        except Exception: pass
        async def _loop():
            # تک‌حلقه ماندگار: هنگام ورود/تغییر پلتفرم client موقتاً None می‌شود؛
            # حلقه نباید برای همیشه تمام شود (وگرنه ساعت و زمان‌بندی کانال مرده می‌ماند).
            while True:
                sleep_s = 2.0
                if st.get("client") is not None:
                    try:
                        cli_now = get_client()
                        if clock_cfg.get("enabled"):
                            await sync_clock(cli_now, False)
                        await process_channel_schedules(cli_now)
                    except Exception:
                        pass
                    try:
                        now_ts = datetime.datetime.now(TEHRAN_TZ).timestamp()
                        pending_dues = [
                            float(t.get("due_ts", 0))
                            for t in st["chan_tasks"]
                            if t.get("status") == "pending" and float(t.get("due_ts", 0)) > 0
                        ]
                        if pending_dues:
                            rem = min(pending_dues) - now_ts
                            if rem <= 0:
                                sleep_s = 0.02
                            elif rem < sleep_s:
                                sleep_s = rem
                    except Exception:
                        pass
                await asyncio.sleep(sleep_s)
        st["_loop_task"] = asyncio.create_task(_loop())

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

    async def enter_selected_platform(plat: str):
        st["platform"] = plat
        try:
            with open(LAST_PLATFORM_FILE, "w", encoding="utf-8") as _lpf:
                _lpf.write(plat)
        except Exception:
            pass
        st["_bg_gen"] = int(st.get("_bg_gen", 0)) + 1
        st["client"] = None
        st["my_ids"] = set()
        st["dialogs"] = []
        st["dialog_entities"] = {}
        st["selected_targets"] = {}
        st["active_target"] = ""
        st["recent_messages"] = []
        st["reply_to_id"] = None
        st["reply_to_preview"] = ""
        st["reply_chat_id"] = ""
        st["turbo_running"] = False
        st["multi_running"] = False
        st["kick_running"] = False
        st["fwd_running"] = False
        _, sm_f, ck_f, ch_f, gb_f = _active_paths()
        clock_cfg.clear()
        clock_cfg.update(load_json(ck_f, {"enabled": True, "style": "bold", "position": "left", "first_name": "", "last_name": "", "bg_keep_alive": True}))
        st["multi_messages"] = load_json(sm_f, [])
        st["chan_tasks"] = load_json(ch_f, [])
        st["active_group_bots"] = load_json(gb_f, [])
        edit_msg_cfg.clear()
        edit_msg_cfg.update(_v3x_edit_msg_sanitize(load_json(_edit_msg_cfg_path(), dict(_V3X_EDIT_MSG_DEFAULTS))))
        enemy_cfg.clear()
        enemy_cfg.update(_v3x_enemy_sanitize(load_json(_enemy_cfg_path(), dict(_V3X_ENEMY_DEFAULTS))))
        offline_cfg.clear()
        offline_cfg.update(_v3x_offline_sanitize(load_json(_offline_cfg_path(), dict(_V3X_OFFLINE_DEFAULTS))))
        st["_special_handler_client"] = None
        # صفحهٔ «در حال اتصال» بلافاصله نمایش داده می‌شود تا UI هرگز پشت اتصال شبکه قفل نشود
        plat_title = "✈️ سلف تلگرام" if plat == "telegram" else "💬 سلف سروش پلاس"
        try:
            page.controls.clear()
            page.add(ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER,
                content=ft.Container(
                    bgcolor=BG_CARD, padding=24, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(
                        spacing=10,
                        tight=True,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text(plat_title, size=18, weight=ft.FontWeight.BOLD, color=RED_NEON, text_align=ft.TextAlign.CENTER),
                            ft.Text("⏳ در حال اتصال به سرور...", size=13, color="#F59E0B", text_align=ft.TextAlign.CENTER),
                        ],
                    ),
                ),
            ))
            page.update()
        except Exception:
            pass
        await asyncio.sleep(0.02)
        try:
            # ورود کتابخانه سنگین در نخ پس‌زمینه انجام می‌شود تا UI هنگام لود قفل نشود
            if plat == "telegram":
                await asyncio.to_thread(_v3x_load_telegram)
            else:
                await asyncio.to_thread(importlib.import_module, "splusthon")
            c = get_client()
            try:
                await asyncio.wait_for(c.connect(), timeout=6 if plat == "telegram" else 10)
            except Exception:
                if plat == "telegram" and hasattr(c, "connect"):
                    try:
                        await asyncio.wait_for(c.connect(), timeout=6)
                    except Exception:
                        pass
            try:
                boost_sqlite_session(c, _active_paths()[0])
            except Exception:
                pass
            st["last_net_ok"] = time.monotonic()
            if await asyncio.wait_for(c.is_user_authorized(), timeout=6.0):
                st["client"] = c
                # شناسه‌های خودی در پس‌زمینه گرفته می‌شوند تا داشبورد معطل شبکه نماند
                asyncio.create_task(get_my_ids(c))
                try:
                    await start_bg(c)
                except Exception:
                    pass
                show_dashboard()
                return
        except Exception as _tg_enter_err:
            if plat == "telegram":
                err_txt = _V3X_TG_ERR if not _V3X_TG_OK and _V3X_TG_ERR else str(_tg_enter_err)
                show_phone(f"وضعیت تلگرام: {err_txt or 'شماره را وارد کنید'}")
                return
        show_phone()

    def show_platform_selector():
        st["_bg_gen"] = int(st.get("_bg_gen", 0)) + 1
        st["turbo_running"] = False
        st["multi_running"] = False
        st["kick_running"] = False
        st["fwd_running"] = False
        page.controls.clear()

        async def _go_tg(e):
            await enter_selected_platform("telegram")

        async def _go_sp(e):
            await enter_selected_platform("soroush")

        b_tg, _ = make_btn("✈️ سلف تلگرام", _go_tg, bgcolor=RED_PRIMARY, height=56)
        b_sp, _ = make_btn("💬 سلف سروش پلاس", _go_sp, bgcolor=RED_DARK, height=56)

        mid_box = ft.Container(
            bgcolor=BG_CARD,
            padding=22,
            border_radius=ft.BorderRadius.all(16),
            border=ft.Border.all(1.5, BORDER_ACTIVE),
            content=ft.Column(
                spacing=14,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Text("V3X SELFBOT", size=22, weight=ft.FontWeight.BOLD, color=RED_NEON, text_align=ft.TextAlign.CENTER),
                    ft.Text("لایسنس تایید شد ✅ — پلتفرم مورد نظر را انتخاب کنید:", size=13, color=TEXT_MUTED, text_align=ft.TextAlign.CENTER),
                    b_tg,
                    b_sp,
                ],
            ),
        )
        page.add(
            ft.Container(
                expand=True,
                padding=ft.Padding.symmetric(vertical=75, horizontal=6),
                alignment=ft.Alignment.CENTER,
                content=mid_box,
            ),
            footer_box(),
        )
        safe_up()

    def _v3x_has_saved_session(plat: str) -> bool:
        base = os.path.basename(TG_SESSION_PATH if plat == "telegram" else SESSION_PATH)
        try:
            for f in os.listdir(STORAGE_DIR):
                if f.startswith(base):
                    p = os.path.join(STORAGE_DIR, f)
                    try:
                        if os.path.isfile(p) and os.path.getsize(p) > 0:
                            return True
                    except Exception:
                        pass
        except Exception:
            pass
        return False

    def _v3x_last_platform() -> str:
        try:
            with open(LAST_PLATFORM_FILE, "r", encoding="utf-8") as _lpf:
                p = (_lpf.read() or "").strip().lower()
            if p in ("soroush", "telegram"):
                return p
        except Exception:
            pass
        # اگر فایل پلتفرم نبود، بر اساس وجود نشست تلگرام حدس بزن
        try:
            if _v3x_has_saved_session("telegram") and not _v3x_has_saved_session("soroush"):
                return "telegram"
        except Exception:
            pass
        return "soroush"

    async def after_lic():
        # ورود خودکار به آخرین پلتفرم استفاده‌شده تا پس از بسته شدن/بازگشت برنامه
        # یا راه‌اندازی مجدد پس‌زمینه، بدون نیاز به لمس کاربر وصل شود و قابلیت‌ها فعال بمانند
        try:
            last_plat = _v3x_last_platform()
            if _v3x_has_saved_session(last_plat):
                await enter_selected_platform(last_plat)
                return
        except Exception:
            pass
        show_platform_selector()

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
        _V3X_GOD_STATE["logged_in"] = False
        _V3X_GOD_STATE["flood_mode"] = False
        _V3X_GOD_STATE["sending_active"] = False
        page.controls.clear()
        inf = ft.Text(msg, size=13, color="#F59E0B", selectable=True)
        pb = ft.TextField(label="شماره موبایل تلگرام (+98...)" if st.get("platform") == "telegram" else "شماره موبایل سروش‌پلاس", hint_text="+989123456789" if st.get("platform") == "telegram" else "09123456789", keyboard_type=ft.KeyboardType.PHONE, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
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
        page.add(ft.Container(bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.2, BORDER_ACTIVE), content=ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("ورود به تلگرام" if st.get("platform") == "telegram" else "ورود به سروش‌پلاس", size=19, weight=ft.FontWeight.BOLD, color=RED_NEON), pb, btn, inf])), footer_box()); safe_up()

    def show_otp():
        _V3X_GOD_STATE["logged_in"] = False
        _V3X_GOD_STATE["flood_mode"] = False
        _V3X_GOD_STATE["sending_active"] = False
        page.controls.clear()
        inf = ft.Text(f"کد تایید به {st['phone']} ارسال شد.", size=13, color=RED_LIGHT)
        cb = ft.TextField(label="کد تایید", hint_text="12345", keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
        pw = ft.TextField(label="رمز دومرحله‌ای", password=True, can_reveal_password=True, visible=st["need_2fa"], text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
        _fa_en = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
        async def _cf(e):
            code = (cb.value or "").translate(_fa_en).strip()
            pwd = (pw.value or "").strip()
            if not st["need_2fa"] and len(code) < 4:
                inf.value, inf.color = "کد تایید را کامل وارد کنید.", RED_NEON
                page.update(); return
            btn.disabled = True
            inf.value, inf.color = "⏳ در حال بررسی کد و ورود...", RED_LIGHT
            page.update()
            try:
                c = get_client()
                if not c.is_connected():
                    await asyncio.wait_for(c.connect(), timeout=10.0)
                if st["need_2fa"]:
                    await asyncio.wait_for(c.sign_in(password=pwd), timeout=15.0)
                else:
                    try:
                        coro = c.sign_in(phone=st["phone"], code=code, phone_code_hash=st["hash"]) if st["hash"] else c.sign_in(st["phone"], code)
                        await asyncio.wait_for(coro, timeout=15.0)
                    except TypeError:
                        await asyncio.wait_for(c.sign_in(st["phone"], code), timeout=15.0)
                btn.disabled = False
                boost_sqlite_session(c, _active_paths()[0])
                asyncio.create_task(get_my_ids(c))
                await start_bg(c)
                show_dashboard()
            except asyncio.TimeoutError:
                btn.disabled = False
                inf.value, inf.color = "⚠️ زمان پاسخ سرور تمام شد؛ دوباره روی تایید بزنید.", "#F59E0B"
                page.update()
            except Exception as ex:
                btn.disabled = False
                err_s = str(ex)
                if "password" in err_s.lower() or "2fa" in err_s.lower():
                    st["need_2fa"], pw.visible = True, True
                    inf.value, inf.color = "رمز دومرحله‌ای را وارد کنید.", "#F59E0B"
                else:
                    inf.value, inf.color = f"❌ خطا: {err_s}", RED_NEON
                page.update()
        async def _bk(e):
            show_phone()
        btn, _ = make_btn("تایید و ورود", _cf, height=46)
        chg, _ = make_btn("تغییر شماره", _bk, color=TEXT_MUTED, kind="text")
        page.add(ft.Container(bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.2, BORDER_ACTIVE), content=ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("تایید کد", size=19, weight=ft.FontWeight.BOLD, color=RED_NEON), cb, pw, btn, chg, inf])), footer_box())
        page.update()


    def show_dashboard():
        _V3X_GOD_STATE["logged_in"] = True
        try:
            _build_dashboard_inner()
        except Exception as _dash_ex:
            import traceback as _tb_d
            page.controls.clear()
            page.add(
                ft.Container(
                    bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.5, RED_NEON),
                    content=ft.Column(spacing=10, controls=[
                        ft.Text("⚠️ خطا در بارگذاری داشبورد", size=17, weight=ft.FontWeight.BOLD, color=RED_NEON),
                        ft.Text(f"{_dash_ex}\n{_tb_d.format_exc()[-450:]}", size=11, color=TEXT_WHITE, selectable=True),
                        make_btn("🔄 تلاش مجدد", lambda e: show_dashboard(), height=42)[0],
                    ]),
                )
            )
            page.update()

    async def _v3x_socket_guardian_2s():
        # این نگهبان تا پایان عمر برنامه زنده می‌ماند؛ در صفحه ورود/تغییر پلتفرم فقط
        # کاری انجام نمی‌دهد و پس از ورود دوباره بدون نیاز به ساخت تسک جدید ادامه می‌دهد.
        while True:
            await asyncio.sleep(1.0)
            if (not _V3X_GOD_STATE.get("logged_in", False)) or st.get("client") is None:
                continue
            try:
                c_g = get_client()
                if _v3x_conn_phase(c_g) != "ok":
                    await _ensure_fast_conn(c_g)
                else:
                    raw_g = getattr(c_g, "_cli", c_g)
                    _v3x_hook_connection_recv(getattr(raw_g, "_sender", None))
                    _v3x_ensure_client_loops(c_g)
                _ensure_special_handler(c_g)
                _v3x_maybe_gc(force=False)
            except Exception:
                pass

    def _build_dashboard_inner():
        _g_task = st.get("_guardian_task")
        if _g_task is None or _g_task.done():
            st["_guardian_task"] = asyncio.create_task(_v3x_socket_guardian_2s())
        page.controls.clear(); c = get_client()
        is_ultra = (st.get("plan") == "ultra")
        if not is_ultra and st["active_tab"] in ("kick", "auto_fwd", "special"):
            st["active_tab"] = "chats"
        _ensure_special_handler(c)
        if _special_any_active():
            _activate_special_now(c)
        plat_tag = "تلگرام" if st.get("platform") == "telegram" else "سروش"
        plan_title = f"👑 V3X Ultra ({plat_tag})" if is_ultra else f"⚡ V3X Pro ({plat_tag})"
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

        _orig_fetch_msgs = fetch_msgs
        async def fetch_msgs(raw: str, lim: int = 15) -> list[dict]:
            res_m = await _orig_fetch_msgs(raw, lim)
            for _it in res_m or []:
                if isinstance(_it, dict) and "text" in _it:
                    _it["text"] = _v3x_clean_preview_text(_it["text"], 42)
            return res_m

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

        def build_af_ld_like_am():
            def _bdr(col_hex: str):
                try:
                    if hasattr(ft, "border") and hasattr(ft.border, "all"):
                        return ft.border.all(1, col_hex)
                except Exception:
                    pass
                return None

            try:
                ld_selected = {}
                ld_dialogs = []
                ld_state = {"running": False, "only_ch": True}

                def _u():
                    try:
                        safe_up()
                    except Exception:
                        try:
                            page.update()
                        except Exception:
                            pass

                def _pill_btn(lbl: str, fn, bg: str = "#991B1B", h: int = 38, full_w: bool = False):
                    btn_c = ft.Container(
                        bgcolor=bg,
                        padding=10,
                        border_radius=16,
                        height=h,
                        on_click=fn,
                        content=ft.Text(lbl, color="#FFFFFF", size=12, weight="bold"),
                    )
                    if full_w:
                        btn_c.expand = True
                    return btn_c

                stat_txt = ft.Text(
                    "لینکدونی‌ها را انتخاب یا لینک آن‌ها را وارد کنید (سریع و بدون لگ).",
                    size=11,
                    color="#6EE7B7",
                )
                cnt_txt = ft.Text(
                    "گپ پیداشده: 0  |  عضویت جدید: 0  |  قبلاً عضو: 0  |  خطا: 0  |  بایگانی: 0",
                    size=11,
                    color="#FBBF24",
                    weight="bold",
                )
                list_col = ft.Column(spacing=5, scroll="auto", height=150)

                def _render(q: str = ""):
                    ql = (q or "").strip().lower()
                    list_col.controls.clear()
                    shown = 0
                    for rid, ttl, is_ch in ld_dialogs:
                        if ld_state["only_ch"] and (not is_ch) and ("لینک" not in ttl):
                            continue
                        if ql and (ql not in ttl.lower()) and (ql not in rid.lower()):
                            continue
                        if shown >= 20:
                            break
                        shown += 1
                        is_sel = rid in ld_selected
                        badge_txt = "✅ انتخاب شد" if is_sel else "انتخاب لینکدونی"
                        badge_bg = "#065F46" if is_sel else "#262630"
                        badge_col = "#6EE7B7" if is_sel else "#A1A1AA"

                        def _toggle_row(ev, r_i=rid, t_l=ttl):
                            if r_i in ld_selected:
                                ld_selected.pop(r_i, None)
                            else:
                                ld_selected[r_i] = t_l
                            _render(srch_box.value or "")

                        row_card = ft.Container(
                            bgcolor="#181820" if not is_sel else "#1E1B24",
                            border=_bdr("#EF4444" if is_sel else "#2D2D3A"),
                            border_radius=12,
                            padding=8,
                            on_click=_toggle_row,
                            content=ft.Row(
                                alignment="spaceBetween",
                                controls=[
                                    ft.Container(
                                        bgcolor=badge_bg,
                                        border_radius=14,
                                        padding=6,
                                        content=ft.Text(badge_txt, size=11, color=badge_col, weight="bold"),
                                    ),
                                    ft.Row(
                                        spacing=6,
                                        controls=[
                                            ft.Text(f"{ttl[:25]}", size=12, color="#F4F4F5", weight="bold"),
                                            ft.Text("📢" if is_ch else "👥", size=13),
                                        ],
                                    ),
                                ],
                            ),
                        )
                        list_col.controls.append(row_card)
                    if shown == 0 and ld_dialogs:
                        list_col.controls.append(ft.Text("موردی با این فیلتر پیدا نشد.", size=11, color="#A1A1AA"))
                    _u()

                srch_box = ft.TextField(
                    label="جستجوی نام یا آیدی لینکدونی...",
                    on_change=lambda ev: _render(ev.control.value),
                    bgcolor="#14141B",
                    border_color="#7F1D1D",
                    border_radius=12,
                )
                man_box = ft.TextField(
                    label="لینک یا آیدی لینکدونی‌های دستی (هر خط یکی)",
                    hint_text="https://splus.ir/Linkv29\n@linkdoni1",
                    multiline=True,
                    min_lines=2,
                    max_lines=3,
                    bgcolor="#14141B",
                    border_color="#7F1D1D",
                    border_radius=12,
                )
                lim_box = ft.TextField(
                    label="تعداد پست هر لینکدونی",
                    value="300",
                    width=145,
                    bgcolor="#14141B",
                    border_color="#7F1D1D",
                    border_radius=12,
                )
                dly_box = ft.TextField(
                    label="تاخیر عضویت (ثانیه)",
                    value="1.0",
                    width=145,
                    bgcolor="#14141B",
                    border_color="#7F1D1D",
                    border_radius=12,
                )

                async def _load_all_channels(e):
                    stat_txt.value = "⏳ در حال دریافت ۲۰ چنل و ۲۰ گپ اخیر..."
                    stat_txt.color = "#FBBF24"
                    _u()
                    try:
                        all_d = await fetch_dialogs(20)
                        ld_dialogs.clear()
                        ld_selected.clear()
                        ch_list = []
                        gr_list = []
                        for d in all_d or []:
                            rid = str(d.get("raw") or d.get("id") or "").strip()
                            ttl = str(d.get("title") or d.get("name") or rid).strip()
                            t_s = str(d.get("type") or "").lower()
                            is_u = bool(d.get("is_user", False) or t_s in ("user", "pv", "پی‌وی"))
                            is_ch = bool(d.get("is_channel", False) or t_s in ("channel", "کانال") or ("لینک" in ttl))
                            if rid and not is_u:
                                if is_ch:
                                    ch_list.append((rid, ttl, True))
                                else:
                                    gr_list.append((rid, ttl, False))
                        ld_dialogs.extend(ch_list + gr_list)
                        ld_state["only_ch"] = len(ch_list) > 0
                        _render(srch_box.value or "")
                        stat_txt.value = f"✅ {len(ch_list)} چنل و {len(gr_list)} گپ اخیر بارگذاری شد."
                        stat_txt.color = "#6EE7B7"
                    except Exception as ex:
                        stat_txt.value = f"❌ خطا در دریافت چنل‌ها: {ex}"
                        stat_txt.color = "#FCA5A5"
                    _u()

                async def _toggle_filter_mode(e):
                    ld_state["only_ch"] = not ld_state["only_ch"]
                    _render(srch_box.value or "")

                async def _select_all_visible(e):
                    ql = (srch_box.value or "").strip().lower()
                    cnt = 0
                    for rid, ttl, is_ch in ld_dialogs:
                        if ld_state["only_ch"] and (not is_ch) and ("لینک" not in ttl):
                            continue
                        if ql and (ql not in ttl.lower()) and (ql not in rid.lower()):
                            continue
                        if cnt >= 20:
                            break
                        ld_selected[rid] = ttl
                        cnt += 1
                    _render(srch_box.value or "")

                async def _run_join(e):
                    if ld_state["running"]:
                        return
                    targets = list(ld_selected.keys()) + [x.strip() for x in (man_box.value or "").splitlines() if x.strip()]
                    targets = list(dict.fromkeys(targets))
                    if not targets:
                        stat_txt.value = "⚠️ ابتدا یک یا چند لینکدونی را انتخاب یا وارد کنید."
                        stat_txt.color = "#FBBF24"
                        _u()
                        return
                    try:
                        p_lim = max(20, min(5000, int(float(lim_box.value or 300))))
                    except Exception:
                        p_lim = 300
                    try:
                        d_sec = max(0.5, min(30.0, float(dly_box.value or 1.0)))
                    except Exception:
                        d_sec = 1.0

                    ld_state["running"] = True
                    _V3X_GOD_STATE["allow_bulk"] = _V3X_GOD_STATE.get("allow_bulk", 0) + 1
                    c = get_client()
                    raw_c = getattr(c, "_cli", c)

                    found_g = joined_g = already_g = fail_g = arch_g = 0
                    def _upd_c():
                        cnt_txt.value = f"گپ پیداشده: {found_g}  |  عضویت جدید: {joined_g}  |  قبلاً عضو: {already_g}  |  خطا: {fail_g}  |  بایگانی: {arch_g}"
                        _u()

                    try:
                        if _v3x_conn_phase(c) != "ok":
                            await ensure_online(c, False)
                        texts = []
                        ign = set()
                        for item in targets:
                            if not ld_state["running"]:
                                break
                            stat_txt.value = f"🔍 در حال باز کردن لینکدونی: {item} ..."
                            stat_txt.color = "#FBBF24"
                            _u()
                            try:
                                ld_e = await _v3x_930_resolve_channel(c, raw_c, item)
                                if ld_e is not None:
                                    ign.add(item.split("/")[-1].lstrip("@").lower())
                                    seen_mids = set()
                                    off_msg_id = 0
                                    while len(seen_mids) < p_lim and ld_state["running"]:
                                        step_n = min(100, p_lim - len(seen_mids))
                                        kw_m = {"limit": step_n}
                                        if off_msg_id > 0:
                                            kw_m["offset_id"] = off_msg_id
                                        batch_m = await _v3x_930_aio.wait_for(raw_c.get_messages(ld_e, **kw_m), timeout=10.0)
                                        if not batch_m:
                                            break
                                        new_in_batch = 0
                                        for m in batch_m:
                                            mid = getattr(m, "id", None)
                                            m_key = mid if mid is not None else id(m)
                                            if m_key not in seen_mids:
                                                seen_mids.add(m_key)
                                                new_in_batch += 1
                                                texts.extend(_v3x_930_collect_msg_texts(m))
                                            if isinstance(mid, int) and mid > 0 and (off_msg_id == 0 or mid < off_msg_id):
                                                off_msg_id = mid
                                        cur_links = _v3x_930_extract_links(texts, ign)
                                        found_g = len(cur_links)
                                        stat_txt.value = f"🔍 اسکن {item}: {len(seen_mids)} پست | {found_g} لینک گپ..."
                                        _upd_c()
                                        await _v3x_930_aio.sleep(0.03)
                                        if new_in_batch == 0 or len(batch_m) < 10:
                                            break
                            except Exception as sc_ex:
                                stat_txt.value = f"⚠️ خطا در خواندن {item}: {sc_ex}"
                                _u()

                        links = _v3x_930_extract_links(texts, ign)
                        found_g = len(links)
                        _upd_c()
                        if not links:
                            stat_txt.value = "⚠️ هیچ لینک گپی در پست‌های این لینکدونی‌ها پیدا نشد."
                            stat_txt.color = "#FBBF24"
                            _u()
                            return

                        for idx_l, gl in enumerate(links, 1):
                            if not ld_state["running"]:
                                break
                            stat_txt.value = f"➕ ({idx_l}/{found_g}) عضویت در: {gl}"
                            stat_txt.color = "#FBBF24"
                            _u()
                            try:
                                if _v3x_conn_phase(c) != "ok":
                                    await ensure_online(c, False)
                                ge, j_status, err_s = await _v3x_930_real_join_group(c, raw_c, gl)
                                if j_status == "joined":
                                    joined_g += 1
                                    if ge is not None and await _v3x_930_mute_and_archive(raw_c, ge):
                                        arch_g += 1
                                elif j_status == "already":
                                    already_g += 1
                                    if ge is not None and await _v3x_930_mute_and_archive(raw_c, ge):
                                        arch_g += 1
                                else:
                                    fail_g += 1
                                    if err_s:
                                        stat_txt.value = f"⚠️ ({idx_l}/{found_g}) ناموفق: {err_s[:55]}"
                                _upd_c()
                            except Exception as jx:
                                fail_g += 1
                                _upd_c()
                                if "flood" in str(jx).lower() or "wait" in str(jx).lower():
                                    ws = getattr(jx, "seconds", 12)
                                    stat_txt.value = f"⏳ محدودیت موقت سرور ({ws} ثانیه)؛ ادامه خودکار..."
                                    _u()
                                    await _v3x_930_aio.sleep(min(int(ws) + 1, 45))
                            await _v3x_930_aio.sleep(d_sec)

                        if ld_state["running"]:
                            stat_txt.value = f"✅ پایان: {joined_g} عضویت جدید و {already_g} قبلاً عضو."
                            stat_txt.color = "#6EE7B7"
                    except Exception as fx:
                        stat_txt.value = f"❌ خطا: {fx}"
                        stat_txt.color = "#FCA5A5"
                    finally:
                        ld_state["running"] = False
                        _V3X_GOD_STATE["allow_bulk"] = max(0, _V3X_GOD_STATE.get("allow_bulk", 1) - 1)
                        _u()

                async def _stop_join(e):
                    ld_state["running"] = False
                    stat_txt.value = "⛔ عملیات متوقف شد."
                    stat_txt.color = "#FCA5A5"
                    _u()

                return ft.Container(
                    bgcolor="#121217",
                    padding=12,
                    border_radius=16,
                    border=_bdr("#7F1D1D"),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Row(
                                alignment="spaceBetween",
                                controls=[
                                    _pill_btn("🔄 دریافت ۲۰ چنل اخیر", _load_all_channels, bg="#881337", h=38),
                                    ft.Text("👑 عضویت از لینکدونی (سبک و بدون لگ)", size=13, weight="bold", color="#FBBF24"),
                                ],
                            ),
                            ft.Container(
                                bgcolor="#0B291E",
                                border=_bdr("#10B981"),
                                border_radius=12,
                                padding=8,
                                content=stat_txt,
                            ),
                            cnt_txt,
                            ft.Row(
                                spacing=6,
                                controls=[
                                    _pill_btn("📢 چنل‌ها / گپ‌ها", _toggle_filter_mode, bg="#262630", h=34),
                                    _pill_btn("✅ انتخاب همه (۲۰ تا)", _select_all_visible, bg="#1E3A8A", h=34),
                                ],
                            ),
                            srch_box,
                            ft.Container(
                                bgcolor="#14141B",
                                padding=6,
                                border_radius=12,
                                border=_bdr("#2D2D3A"),
                                content=list_col,
                            ),
                            man_box,
                            ft.Row(wrap=True, spacing=8, controls=[lim_box, dly_box]),
                            ft.Row(
                                spacing=8,
                                controls=[
                                    _pill_btn("🚀 شروع عضویت + میوت و بایگانی", _run_join, bg="#DC2626", h=44, full_w=True),
                                    _pill_btn("⛔ توقف", _stop_join, bg="#3F3F46", h=44),
                                ],
                            ),
                        ],
                    ),
                )
            except Exception as _ui_err:
                return ft.Container(
                    bgcolor="#121217",
                    padding=10,
                    border_radius=12,
                    content=ft.Text(f"⚠️ خطای پنل لینکدونی: {_ui_err}", size=11, color="#FCA5A5"),
                )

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
            async def _rel(e): log("در حال دریافت چت‌ها...", RED_LIGHT); r = await fetch_dialogs(500); draw_c(); log(f"{len(r)} چت بارگذاری شد ✅", "#10B981")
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
            sp_c, sp_r = make_toggle("🌊 ارسال یکنواخت بدون قطع (ضد-فریز سرور)", "تنظیم خودکار فاصله بین پیام‌ها برای جلوگیری از قفل شدن سرور روی ۲۵/۵۰ پیام", st.get("smooth_pace", True), lambda v: (st.update({"smooth_pace": v}), safe_up()))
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
            _ms_last_ui = [0.0]
            def set_ms(t: str, col: str = "#10B981"):
                _now_u = time.monotonic()
                if st.get("multi_running") and col == "#10B981" and (_now_u - _ms_last_ui[0] < 0.45):
                    return
                _ms_last_ui[0] = _now_u
                st["multi_status"] = t; stat.value, stat.color = t, col; up_ctrl(stat)

            async def run_m():
                rounds = max(1, int(st["multi_rounds"] or 1)) if (st["multi_rounds"] or "").isdigit() else 1
                rate = max(1, min(25, int(st["multi_rate"] or 10))) if (st["multi_rate"] or "").isdigit() else 10
                try: dly = max(0.0, float(st["multi_delay"] or 0.0))
                except ValueError: dly = 0.0
                use_al, use_rh = bool(al_r["val"]), bool(rh_r["val"])
                st["smooth_pace"] = bool(sp_r["val"])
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
                    _V3X_GOD_STATE["sending_active"] = True
                    boost_sqlite_session(c, _active_paths()[0])
                    await ensure_online(c, False)
                    peers = {t: await resolve_peer(c, t) for t in tgts}
                    reps = {t: (st["reply_to_id"] if st["reply_chat_id"] == t else None) for t in tgts}

                    async def _ui_ticker():
                        while st["multi_running"]:
                            await asyncio.sleep(0.55)
                            if not st["multi_running"]: break
                            if flood_box[0] > 0:
                                set_ms(f"⏳ {st.get('_last_send_err') or f'محدودیت سرور ({flood_box[0]}ث)'} | ارسال شده: {box['done']}/{total}", "#F59E0B")
                            else:
                                rps = box["done"] / max(0.1, time.monotonic() - t0)
                                fail_txt = f" | خطا: {box['fail']}" if box["fail"] else ""
                                set_ms(f"⚡ فعال: {box['done']}/{total}{fail_txt} | سرعت: {rps:.1f}/ث", "#10B981")

                    async def _worker(wid: int):
                        # حداکثر سرعت: بدون تاخیر اولیه و بدون مکث بین پیام‌ها
                        try:
                            while st["multi_running"]:
                                i = box["idx"]
                                if i >= total: break
                                box["idx"] = i + 1
                                rem = i % (n_t * n_m)
                                # پخش پیام‌ها بین کانال‌ها به‌جای رگبار پشت‌سرهم روی یک کانال:
                                # هر کانال پیام‌هایش را به ترتیب می‌گیرد ولی فاصله بین دو پیام
                                # هم‌کانال حداقل به اندازه یک دور کامل کانال‌ها می‌شود.
                                rt = tgts[rem % n_t]
                                tx = msgs[(rem // n_t) % n_m]
                                ok = await send_pipeline_msg(c, peers[rt], rt, tx, reps[rt], rpool if n_t == 1 else None, flood_box, run_mode="multi")
                                if ok:
                                    box["done"] += 1
                                else:
                                    if not st["multi_running"]: break
                                    box["fail"] += 1
                                if dly > 0 and box["idx"] < total and st["multi_running"]:
                                    await asyncio.sleep(dly)
                                else:
                                    await asyncio.sleep(0)
                        except asyncio.CancelledError:
                            raise
                        except Exception as _wex:
                            # خطای یک worker هرگز نباید کل دسته را قطع کند
                            box["fail"] += 1
                            st["_last_send_err"] = f"{type(_wex).__name__}: {str(_wex)[:40]}"
                            st["_other_err_cnt"] = st.get("_other_err_cnt", 0) + 1

                    tk = asyncio.create_task(_ui_ticker())
                    workers_cnt = min(rate, total) if use_al else min(4, total)
                    await asyncio.gather(*(_worker(w) for w in range(workers_cnt)))
                    was_running = st["multi_running"]
                    st["multi_running"] = False
                    tk.cancel()
                    _diag = ""
                    if st.get("_pause_cnt") or st.get("_timeout_cnt") or st.get("_other_err_cnt"):
                        _le = f" | {st['_last_send_err']}" if st.get("_last_send_err") else ""
                        _diag = f" | مکث: {st.get('_pause_cnt',0)}({st.get('_pause_sec',0)}ث) TO:{st.get('_timeout_cnt',0)} E:{st.get('_other_err_cnt',0)}{_le}"
                    _pace_note = ""
                    try:
                        if send_gate.peer_ceiling > 0 or send_gate.global_ceiling > 0 or send_gate.peer_gap > send_gate._MIN_PEER_GAP + 1e-4:
                            _pace_note = f" | گام امن: {send_gate.peer_gap:.2f}s"
                    except Exception:
                        pass
                    set_ms((f"✅ پایان ارسال: {box['done']}/{total}" if was_running else f"⛔ متوقف شد: {box['done']}/{total}") + _diag + _pace_note, "#10B981" if was_running else "#F59E0B")
                except Exception as ex:
                    set_ms(f"❌ خطا: {ex}", RED_NEON)
                finally:
                    st["multi_running"] = False; _V3X_GOD_STATE["sending_active"] = bool(st.get("turbo_running")); ml.value, mb.bgcolor = "🚀 شروع ارسال چندتایی", RED_PRIMARY; up_ctrl(mb)

            async def _tog(e):
                if st["multi_running"]: st["multi_running"] = False; set_ms("⏳ در حال توقف فوری...", "#F59E0B"); return
                _old_mt = st.get("_multi_task")
                if _old_mt is not None and not _old_mt.done():
                    set_ms("⏳ در حال توقف دسته قبلی؛ چند لحظه صبر کنید...", "#F59E0B"); return
                st.update({"multi_rounds": ri.value or "10", "multi_rate": rti.value or "10", "multi_delay": di.value or "0", "multi_running": True, "_pause_cnt": 0, "_pause_sec": 0, "_timeout_cnt": 0, "_other_err_cnt": 0, "_last_send_err": ""})
                ml.value, mb.bgcolor = "⛔ توقف ارسال", RED_DARK; up_ctrl(mb); st["_multi_task"] = asyncio.create_task(run_m())
            async def _add(e):
                v = (ni.value or "").strip()
                if v: st["multi_messages"].append(v); ni.value = ""; draw_it(); calc_sum(); safe_up()
            async def _sav(e): save_json(_active_paths()[1], st["multi_messages"]); log("ذخیره شد ✅", "#10B981")

            ab, _ = make_btn("➕ افزودن", _add, height=38, expand=True); sb, _ = make_btn("💾 ذخیره", _sav, bgcolor=RED_DARK, height=38, expand=True)
            mb, ml = make_btn("⛔ توقف ارسال" if st["multi_running"] else "🚀 شروع ارسال چندتایی", _tog, bgcolor=RED_DARK if st["multi_running"] else RED_PRIMARY, height=44)
            draw_it(); calc_sum()
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("📨 ارسال چندتایی پرسرعت", size=15, weight=ft.FontWeight.BOLD), rep_banner(), tb, mc, ni, ft.Row(spacing=6, controls=[ab, sb]), icol, ft.Row(spacing=5, controls=[ri, rti, di]), sl, al_c, sp_c, rh_c, mb, stat]))

        # ==========================================
        # تب ۳: ارسال توربو
        # ==========================================
        def build_turbo():
            tb = ft.TextField(label="آیدی یا شناسه مقصد", value=st["active_target"], text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, on_change=lambda e: set_tgt(e.control.value or ""))
            mi = ft.TextField(label="متن پیام توربو", bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)
            al_c, al_r = make_toggle("⚡ موتور ضدهنگ در پی‌وی شلوغ (Pipeline)", "کانال‌های موازی مستقل بدون انتظار برای پیام‌های معلق طرف مقابل", st["anti_lag"], lambda v: (st.update({"anti_lag": v}), safe_up()))
            sp_c, sp_r = make_toggle("🌊 ارسال یکنواخت بدون قطع (ضد-فریز سرور)", "تنظیم خودکار فاصله بین پیام‌ها برای جلوگیری از قفل شدن سرور روی ۲۵/۵۰ پیام", st.get("smooth_pace", True), lambda v: (st.update({"smooth_pace": v}), safe_up()))
            rh_c, rh_r = make_toggle("↩️ پرش خودکار ریپلای (بدون تغییر در متن)", "ارسال دقیق متن شما به عنوان ریپلای روی پیام‌های اخیر", st["reply_hop"], lambda v: (st.update({"reply_hop": v}), safe_up()))
            def _cfg(e): st.update({"turbo_count": ci.value or "100", "turbo_rate": tri.value or "10", "turbo_delay": di.value or "0"})
            ci = ft.TextField(label="تعداد کل", value=st["turbo_count"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, expand=True, on_change=_cfg)
            tri = ft.TextField(label="کانال همزمان", value=st["turbo_rate"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_ACTIVE, expand=True, on_change=_cfg)
            di = ft.TextField(label="تاخیر (0=فوری)", value=st["turbo_delay"], keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, expand=True, on_change=_cfg)
            stat = ft.Text(st["turbo_status"], size=12, color="#10B981" if st["turbo_running"] else TEXT_MUTED)
            _ts_last_ui = [0.0]
            def set_ts(t: str, col: str = "#10B981"):
                _now_u = time.monotonic()
                if st.get("turbo_running") and col == "#10B981" and (_now_u - _ts_last_ui[0] < 0.45):
                    return
                _ts_last_ui[0] = _now_u
                st["turbo_status"] = t; stat.value, stat.color = t, col; up_ctrl(stat)

            async def run_t():
                total = max(1, int(st["turbo_count"] or 100)) if (st["turbo_count"] or "").isdigit() else 100
                rate = max(1, min(25, int(st["turbo_rate"] or 10))) if (st["turbo_rate"] or "").isdigit() else 10
                try: dly = max(0.0, float(st["turbo_delay"] or 0.0))
                except ValueError: dly = 0.0
                use_al, use_rh = bool(al_r["val"]), bool(rh_r["val"])
                st["smooth_pace"] = bool(sp_r["val"])
                rpool = [m["id"] for m in st["recent_messages"][:10] if m.get("id") is not None] if use_rh else None
                raw_t, txt = (tb.value or "").strip(), (mi.value or "").strip()
                rep = st["reply_to_id"] if st["reply_chat_id"] == raw_t else None
                box = {"idx": 0, "done": 0, "fail": 0}
                flood_box = [0]
                t0 = time.monotonic()

                try:
                    _V3X_GOD_STATE["sending_active"] = True
                    boost_sqlite_session(c, _active_paths()[0])
                    await ensure_online(c, False)
                    peer = await resolve_peer(c, raw_t)

                    async def _ui_ticker():
                        while st["turbo_running"]:
                            await asyncio.sleep(0.55)
                            if not st["turbo_running"]: break
                            if flood_box[0] > 0:
                                set_ts(f"⏳ {st.get('_last_send_err') or f'محدودیت سرور ({flood_box[0]}ث)'} | ارسال شده: {box['done']}/{total}", "#F59E0B")
                            else:
                                rps = box["done"] / max(0.1, time.monotonic() - t0)
                                fail_txt = f" | خطا: {box['fail']}" if box["fail"] else ""
                                set_ts(f"⚡ فعال: {box['done']}/{total}{fail_txt} | سرعت: {rps:.1f}/ث", "#10B981")

                    async def _worker(wid: int):
                        # حداکثر سرعت: بدون تاخیر اولیه و بدون مکث بین پیام‌ها
                        try:
                            while st["turbo_running"]:
                                i = box["idx"]
                                if i >= total: break
                                box["idx"] = i + 1
                                ok = await send_pipeline_msg(c, peer, raw_t, txt, rep, rpool, flood_box, run_mode="turbo")
                                if ok:
                                    box["done"] += 1
                                else:
                                    if not st["turbo_running"]: break
                                    box["fail"] += 1
                                if dly > 0 and box["idx"] < total and st["turbo_running"]:
                                    await asyncio.sleep(dly)
                                else:
                                    await asyncio.sleep(0)
                        except asyncio.CancelledError:
                            raise
                        except Exception as _wex:
                            # خطای یک worker هرگز نباید کل دسته را قطع کند
                            box["fail"] += 1
                            st["_last_send_err"] = f"{type(_wex).__name__}: {str(_wex)[:40]}"
                            st["_other_err_cnt"] = st.get("_other_err_cnt", 0) + 1

                    tk = asyncio.create_task(_ui_ticker())
                    workers_cnt = min(rate, total) if use_al else min(4, total)
                    await asyncio.gather(*(_worker(w) for w in range(workers_cnt)))
                    was_running = st["turbo_running"]
                    st["turbo_running"] = False
                    tk.cancel()
                    _diag = ""
                    if st.get("_pause_cnt") or st.get("_timeout_cnt") or st.get("_other_err_cnt"):
                        _le = f" | {st['_last_send_err']}" if st.get("_last_send_err") else ""
                        _diag = f" | مکث: {st.get('_pause_cnt',0)}({st.get('_pause_sec',0)}ث) TO:{st.get('_timeout_cnt',0)} E:{st.get('_other_err_cnt',0)}{_le}"
                    _pace_note = ""
                    try:
                        if send_gate.peer_ceiling > 0 or send_gate.global_ceiling > 0 or send_gate.peer_gap > send_gate._MIN_PEER_GAP + 1e-4:
                            _pace_note = f" | گام امن: {send_gate.peer_gap:.2f}s"
                    except Exception:
                        pass
                    set_ts((f"✅ پایان ارسال: {box['done']}/{total}" if was_running else f"⛔ متوقف شد: {box['done']}/{total}") + _diag + _pace_note, "#10B981" if was_running else "#F59E0B")
                except Exception as ex:
                    set_ts(f"❌ خطا: {ex}", RED_NEON)
                finally:
                    st["turbo_running"] = False; _V3X_GOD_STATE["sending_active"] = bool(st.get("multi_running")); tl.value, tbtn.bgcolor = "🚀 شروع توربو", RED_PRIMARY; up_ctrl(tbtn)

            async def _tog(e):
                if st["turbo_running"]: st["turbo_running"] = False; set_ts("⏳ در حال توقف فوری...", "#F59E0B"); return
                if not (tb.value or "").strip() or not (mi.value or "").strip(): return
                _old_tt = st.get("_turbo_task")
                if _old_tt is not None and not _old_tt.done():
                    set_ts("⏳ در حال توقف دسته قبلی؛ چند لحظه صبر کنید...", "#F59E0B"); return
                st.update({"turbo_count": ci.value or "100", "turbo_rate": tri.value or "10", "turbo_delay": di.value or "0", "turbo_running": True, "_pause_cnt": 0, "_pause_sec": 0, "_timeout_cnt": 0, "_other_err_cnt": 0, "_last_send_err": ""})
                tl.value, tbtn.bgcolor = "⛔ توقف توربو", RED_DARK; up_ctrl(tbtn); st["_turbo_task"] = asyncio.create_task(run_t())

            tbtn, tl = make_btn("⛔ توقف توربو" if st["turbo_running"] else "🚀 شروع توربو", _tog, bgcolor=RED_DARK if st["turbo_running"] else RED_PRIMARY, height=44)
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("🚀 ارسال توربو فوق‌سریع", size=15, weight=ft.FontWeight.BOLD), rep_banner(), tb, mi, ft.Row(spacing=5, controls=[ci, tri, di]), al_c, sp_c, rh_c, tbtn, stat]))

        # ==========================================
        # تب ۴: بات کانال (زمان‌بندی پست کلیپ و متن)
        # ==========================================
        # تب ۴: بات کانال (انتشار زیر ۰ ثانیه + اجرا در پس‌زمینه حتی با بسته بودن برنامه)
        # ==========================================
        # تب ۴: بات کانال (انتشار دقیق زیر ۰ ثانیه + آپلود مستقیم عکس و ویدیو)
        # ==========================================
        def build_chan_bot():
            st.setdefault("chan_media_url", "")
            ch_col = ft.Column(spacing=5, height=130, scroll=ft.ScrollMode.AUTO)
            sel_ch_lbl = ft.Text(
                f"📢 کانال انتخاب‌شده: {st['chan_target_title']} ({st['chan_target_id']})" if st["chan_target_id"] else "⚠️ ابتدا یک کانال از لیست زیر انتخاب کنید",
                size=12, color="#10B981" if st["chan_target_id"] else "#F59E0B", weight=ft.FontWeight.W_600,
            )

            def _clip_label_text(p: str) -> str:
                if p and os.path.exists(p):
                    sz_mb = os.path.getsize(p) / (1024 * 1024)
                    return f"🎬 فایل آماده ارسال: {os.path.basename(p)} ({sz_mb:.1f} MB)"
                return "🎬 کلیپ یا عکسی انتخاب نشده (اختیاری)"

            clip_lbl = ft.Text(
                _clip_label_text(st.get("chan_clip_path", "")),
                size=11,
                color="#10B981" if (st.get("chan_clip_path") and os.path.exists(st["chan_clip_path"])) else TEXT_MUTED,
            )

            def _on_clip_picked(p: str):
                if p and os.path.exists(p):
                    try:
                        ext_c = os.path.splitext(p)[1] or ".mp4"
                        perm_p = os.path.join(STORAGE_DIR, f"chan_picked_{int(time.time() * 1000)}{ext_c}")
                        if os.path.abspath(p) != os.path.abspath(perm_p):
                            _v3x_shutil.copy2(p, perm_p)
                            st["chan_clip_path"] = perm_p
                            p = perm_p
                    except Exception:
                        pass
                clip_lbl.value = _clip_label_text(p)
                clip_lbl.color = "#10B981" if (p and os.path.exists(p)) else RED_NEON
                safe_up()

            st["on_clip_picked_cb"] = _on_clip_picked

            url_in = ft.TextField(
                label="🔗 یا لینک مستقیم دانلود ویدیو/فایل (اختیاری)",
                value=st.get("chan_media_url", ""),
                hint_text="https://example.com/video.mp4",
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_ACTIVE,
                on_change=lambda e: st.update({"chan_media_url": (e.control.value or "").strip()}),
            )
            cap_in = ft.TextField(
                label="متن پست یا کپشن زیر کلیپ/عکس",
                value=st["chan_caption"],
                multiline=True,
                min_lines=2,
                max_lines=4,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
                on_change=lambda e: st.update({"chan_caption": e.control.value or ""}),
            )
            date_in = ft.TextField(
                label="تاریخ (YYYY-MM-DD)",
                value=st["chan_date"],
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_CRIMSON,
                expand=2,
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
                asyncio.create_task(resolve_peer(get_client(), cid))

            async def _send_now_task(e, idx: int):
                if 0 <= idx < len(st["chan_tasks"]):
                    tk_item = st["chan_tasks"][idx]
                    tk_item["status"] = "running"
                    c_stat.value, c_stat.color = "⏳ در حال آپلود و انتشار در کانال...", "#38BDF8"
                    draw_queue()
                    safe_up()
                    ok, info_msg = await send_channel_post(
                        get_client(),
                        tk_item["channel_id"],
                        tk_item.get("clip_path", ""),
                        tk_item.get("caption", ""),
                        tk_item.get("media_url", ""),
                    )
                    tk_item["status"] = "done" if ok else "failed"
                    tk_item["result"] = info_msg
                    save_json(_active_paths()[3], st["chan_tasks"])
                    c_stat.value, c_stat.color = info_msg, "#10B981" if ok else RED_NEON
                    draw_queue()
                    safe_up()

            def draw_queue():
                q_col.controls.clear()
                if not st["chan_tasks"]:
                    q_col.controls.append(ft.Text("صف زمان‌بندی خالی است.", size=12, color=TEXT_MUTED))
                    return
                for idx, tk_item in enumerate(st["chan_tasks"]):
                    stt = tk_item.get("status", "pending")
                    if stt == "done":
                        badge, b_col = "✅ منتشر شد", "#10B981"
                    elif stt == "failed":
                        badge, b_col = f"❌ {tk_item.get('result', 'خطا')}", RED_NEON
                    elif stt == "running":
                        badge, b_col = "⏳ در حال آپلود و انتشار...", "#38BDF8"
                    else:
                        badge, b_col = "⏳ در صف انتشار", "#F59E0B"
                    has_media = "🔗 لینک + " if tk_item.get("media_url") else ("🎬 کلیپ/عکس + " if tk_item.get("clip_path") else "📝 ")
                    del_b, _ = make_btn("حذف", bind_async(_del_task, idx), color=RED_NEON, kind="text")
                    act_btns = [del_b]
                    if stt in ("pending", "failed"):
                        now_b, _ = make_btn("🚀 ارسال فوری", bind_async(_send_now_task, idx), color="#10B981", kind="text")
                        act_btns.insert(0, now_b)
                    q_col.controls.append(ft.Container(
                        padding=ft.Padding.all(8),
                        border_radius=ft.BorderRadius.all(8),
                        bgcolor=BG_INPUT,
                        border=ft.Border.all(1, BORDER_CRIMSON),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Column(spacing=2, expand=True, controls=[
                                ft.Text(f"{badge} | 📢 {tk_item.get('channel_title', '')} | 🕒 {tk_item.get('when_str', '')}", size=11, color=b_col, weight=ft.FontWeight.BOLD),
                                ft.Text(f"{has_media}{(tk_item.get('caption') or 'بدون متن')[:45]}", size=12, color=TEXT_WHITE, max_lines=1),
                            ]),
                            ft.Row(spacing=2, controls=act_btns),
                        ]),
                    ))

            async def _del_task(e, idx: int):
                if 0 <= idx < len(st["chan_tasks"]):
                    removed = st["chan_tasks"].pop(idx)
                    save_json(_active_paths()[3], st["chan_tasks"])
                    cp_old = removed.get("clip_path", "")
                    if cp_old and os.path.exists(cp_old):
                        try: os.remove(cp_old)
                        except Exception: pass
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
                clip_lbl.value, clip_lbl.color = "🎬 کلیپ یا عکسی انتخاب نشده (اختیاری)", TEXT_MUTED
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
                murl = (url_in.value or "").strip()
                if not cap and not cp and not murl:
                    c_stat.value, c_stat.color = "❌ حداقل یک کلیپ/عکس، لینک یا متن وارد کنید!", RED_NEON; safe_up(); return
                try:
                    d_parts = [int(x) for x in (date_in.value or "").strip().split("-")]
                    hh = max(0, min(23, int(hour_in.value or 0)))
                    mm = max(0, min(59, int(min_in.value or 0)))
                    target_dt = datetime.datetime(d_parts[0], d_parts[1], d_parts[2], hh, mm, tzinfo=TEHRAN_TZ)
                except Exception:
                    c_stat.value, c_stat.color = "❌ فرمت تاریخ یا ساعت نامعتبر است (مثال: 2026-12-02).", RED_NEON; safe_up(); return

                when_str = target_dt.strftime("%Y-%m-%d %H:%M")
                tid_new = str(int(time.time() * 1000))
                if cp and os.path.exists(cp):
                    try:
                        ext_c = os.path.splitext(cp)[1] or ".mp4"
                        perm_cp = os.path.join(STORAGE_DIR, f"chan_media_{tid_new}{ext_c}")
                        if os.path.abspath(cp) != os.path.abspath(perm_cp):
                            _v3x_shutil.copy2(cp, perm_cp)
                            cp = perm_cp
                    except Exception:
                        pass

                task_obj = {
                    "task_id": tid_new,
                    "channel_id": cid,
                    "channel_title": st["chan_target_title"] or cid,
                    "clip_path": cp,
                    "media_url": murl,
                    "caption": cap,
                    "when_str": when_str,
                    "due_ts": target_dt.timestamp(),
                    "status": "pending",
                }
                st["chan_tasks"].append(task_obj)
                save_json(_active_paths()[3], st["chan_tasks"])
                st["chan_clip_path"] = ""
                st["chan_media_url"] = ""
                st["chan_caption"] = ""
                cap_in.value = ""
                url_in.value = ""
                clip_lbl.value, clip_lbl.color = "🎬 کلیپ یا عکسی انتخاب نشده (اختیاری)", TEXT_MUTED
                c_stat.value, c_stat.color = f"✅ در صف ثبت شد ({when_str})؛ سر همان ثانیه منتشر می‌شود!", "#10B981"
                draw_queue()
                safe_up()

            async def _rel_chans(e):
                rch_b.disabled = True
                c_stat.value, c_stat.color = "⏳ در حال بروزرسانی کانال‌ها...", "#F59E0B"; safe_up()
                try:
                    await asyncio.wait_for(fetch_dialogs(500), timeout=25.0)
                    draw_channels()
                    c_stat.value, c_stat.color = "✅ لیست کانال‌ها بروزرسانی شد.", "#10B981"
                except Exception:
                    c_stat.value, c_stat.color = "⚠️ زمان دریافت طولانی شد؛ دوباره امتحان کنید.", "#F59E0B"
                finally:
                    rch_b.disabled = False
                    safe_up()

            st["on_dlg_cb"] = lambda: (draw_channels(), safe_up())
            st["on_chan_queue_cb"] = lambda: (draw_queue(), safe_up())
            rch_b, _ = make_btn("🔄 بروزرسانی کانال‌ها", _rel_chans, height=36, expand=True)
            pf_b, _ = make_btn("🎬 انتخاب کلیپ یا عکس", _pick_file, bgcolor=RED_DARK, height=38, expand=True)
            cf_b, _ = make_btn("✖️ حذف فایل", _clr_clip, color=RED_NEON, kind="text")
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
                            ft.Text("📢 بات کانال (انتشار دقیق زیر ۰ ثانیه)", size=14, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                        ]),
                        rch_b,
                        sel_ch_lbl,
                        ch_col,
                        ft.Row(spacing=6, controls=[pf_b, cf_b]),
                        clip_lbl,
                        url_in,
                        cap_in,
                        ft.Row(spacing=5, controls=[date_in, hour_in, min_in]),
                        ft.Row(spacing=5, controls=[qt1, qt2, qt3]),
                        add_q_b,
                        c_stat,
                    ]),
                ),
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON),
                    content=ft.Column(spacing=6, controls=[
                        ft.Text("📋 صف فعالیت‌های زمان‌بندی‌شده کانال", size=13, weight=ft.FontWeight.BOLD, color=RED_LIGHT),
                        q_col,
                    ]),
                ),
            ])

        # ==========================================
        def build_group_bot():
            gb_col = ft.Column(spacing=5, height=150, scroll=ft.ScrollMode.AUTO)
            st.setdefault("gbot_invite_link", "")
            gb_link_in = ft.TextField(
                label="لینک دعوت گپ خصوصی (خودکار دریافت می‌شود)",
                value=st.get("gbot_invite_link", ""),
                hint_text="https://splus.ir/joingroup/...",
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

            async def _fetch_link_bg(cid: str):
                try:
                    cli = get_client()
                    await ensure_online(cli, False)
                    _, _, lk = await _get_chat_join_info(cli, cid)
                    if lk and st.get("gbot_target_id") == cid:
                        st["gbot_invite_link"] = lk
                        gb_link_in.value = lk
                        gb_stat.value, gb_stat.color = f"🔗 لینک دعوت خصوصی گپ دریافت شد: {lk}", "#10B981"
                        safe_up()
                except Exception:
                    pass

            async def _pick_gb_grp(e, cid: str, title: str):
                st.update({"gbot_target_id": cid, "gbot_target_title": title})
                sel_gb_lbl.value, sel_gb_lbl.color = f"🛡️ گپ انتخاب‌شده: {title} ({cid})", "#10B981"
                draw_gb_groups()
                safe_up()
                asyncio.create_task(_fetch_link_bg(cid))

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
                    if rem_cid:
                        asyncio.create_task(_send_bg_cmd(get_client(), text_cmd=f"V3X_GBOT_LEAVE|{rem_cid}"))
                    try:
                        lic_k = str(load_json(LIC_FILE, {}).get("key", "")).strip()
                        import httpx
                        async with httpx.AsyncClient(timeout=8.0) as http:
                            await http.post(f"{LICENSE_URL.rstrip('/')}/api/group-bot/deactivate", json={"key": lic_k, "hwid": did, "group_id": rem_cid})
                    except Exception:
                        pass

            async def _activate_group_bot(e):
                if st.get("platform") == "telegram":
                    cid = str(st.get("gbot_target_id") or "").strip()
                    if not cid:
                        gb_stat.value, gb_stat.color = "لطفاً ابتدا یک گپ تلگرام را از لیست انتخاب کنید.", RED_NEON
                        safe_up(); return
                    g_title = st.get("gbot_target_title") or next((x["title"] for x in st["dialogs"] if str(x["id"]) == cid), cid)
                    if any(str(x.get("group_id")) == cid for x in st.get("active_group_bots", [])):
                        gb_stat.value, gb_stat.color = f"بات شیشه‌ای تلگرام هم‌اکنون در «{g_title}» فعال است ✅", "#10B981"
                        safe_up(); return
                    try: confirm_gb_btn.disabled = True
                    except Exception: pass
                    gb_stat.value, gb_stat.color = "⏳ در حال افزودن بات شیشه‌ای تلگرام به گپ و ادمین کردن...", "#F59E0B"
                    safe_up()
                    try:
                        cli = get_client()
                        import httpx
                        async with httpx.AsyncClient(timeout=12.0) as hc:
                            gm = await hc.get(f"https://api.telegram.org/bot{LOCKED_TG_BOT_TOKEN}/getMe")
                            b_user = gm.json()["result"]["username"]
                        bot_ent = await cli.get_entity(f"@{b_user}")
                        bot_inp = await cli.get_input_entity(bot_ent)
                        grp_inp = await cli.get_input_entity(int(cid))
                        _v3x_load_telegram()
                        try:
                            await cli._cli(_TgInviteToChannelReq(channel=grp_inp, users=[bot_inp]))
                        except Exception:
                            try:
                                await cli._cli(_TgAddChatUserReq(chat_id=abs(int(cid)), user_id=bot_inp, fwd_limit=10))
                            except Exception:
                                pass
                        await asyncio.sleep(0.6)
                        try:
                            _rights = _TgChatAdminRights(
                                change_info=True, post_messages=True, edit_messages=True,
                                delete_messages=True, ban_users=True, invite_users=True,
                                pin_messages=True, add_admins=False, manage_call=True,
                            )
                            await cli._cli(_TgEditAdminReq(channel=grp_inp, user_id=bot_inp, admin_rights=_rights, rank="V3X Admin"))
                        except Exception:
                            pass
                        st.setdefault("active_group_bots", []).append({
                            "group_id": cid,
                            "group_title": g_title,
                            "invite_link": f"@{b_user}",
                            "bot_admin": True,
                            "activated_at": datetime.datetime.now(TEHRAN_TZ).strftime("%Y-%m-%d %H:%M"),
                        })
                        save_json(_active_paths()[4], st["active_group_bots"])
                        draw_active_gb()
                        gb_stat.value, gb_stat.color = f"✅ بات شیشه‌ای @{b_user} به «{g_title}» اضافه و ادمین شد! در گپ «پنل» یا «پیشی» بفرستید.", "#10B981"
                    except Exception as ex_tg_gb:
                        gb_stat.value, gb_stat.color = f"❌ خطا در افزودن بات تلگرام: {ex_tg_gb}", RED_NEON
                    finally:
                        try: confirm_gb_btn.disabled = False
                        except Exception: pass
                        safe_up()
                    return

                from splusthon.tl.functions.channels import EditAdminRequest
                from splusthon.tl.types import ChatAdminRights

                cid = st["gbot_target_id"]
                title = st["gbot_target_title"] or cid
                if not cid:
                    gb_stat.value, gb_stat.color = "❌ ابتدا یک گپ از لیست انتخاب کنید!", RED_NEON
                    safe_up()
                    return

                confirm_gb_btn.disabled = True
                gb_stat.value, gb_stat.color = "⏳ در حال عضویت خودکار بات و ادمین کردن...", "#F59E0B"
                safe_up()
                try:
                    cli = get_client()
                    await ensure_online(cli, False)
                    target_inp, _, auto_link = await _get_chat_join_info(cli, cid)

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

                    bot_ent, _ = await _resolve_bg_helper_peer(cli, False)
                    await _send_bg_cmd(cli, text_cmd=f"V3X_GBOT_JOIN|{cid}|{inv_link}")

                    lic_k = str(load_json(LIC_FILE, {}).get("key", "")).strip()
                    exp_str = "مطابق اعتبار لایسنس"
                    try:
                        import httpx
                        async with httpx.AsyncClient(timeout=8.0) as http:
                            resp = await http.post(
                                f"{LICENSE_URL.rstrip('/')}/api/group-bot/activate",
                                json={
                                    "key": lic_k,
                                    "hwid": did,
                                    "group_id": cid,
                                    "group_title": title,
                                    "invite_link": inv_link,
                                    "bot_id": "@V3XSYS",
                                },
                            )
                            data = resp.json()
                            if data.get("expires_at"):
                                exp_str = str(data["expires_at"])[:16].replace("T", " ")
                    except Exception:
                        pass

                    await asyncio.sleep(1.5)
                    promoted_ok = False
                    target_bot_member = bot_ent or 71067827
                    try:
                        await asyncio.wait_for(
                            cli.edit_admin(
                                target_inp,
                                target_bot_member,
                                change_info=True, post_messages=True, edit_messages=True,
                                delete_messages=True, ban_users=True, invite_users=True,
                                pin_messages=True, add_admins=True, manage_call=True,
                                anonymous=False, is_admin=True, title="bot",
                            ),
                            timeout=5.0,
                        )
                        promoted_ok = True
                    except Exception:
                        try:
                            rights = ChatAdminRights(
                                change_info=True, post_messages=True, edit_messages=True,
                                delete_messages=True, ban_users=True, invite_users=True,
                                pin_messages=True, add_admins=True, manage_call=True,
                                anonymous=False, other=True,
                            )
                            await asyncio.wait_for(
                                cli(EditAdminRequest(channel=target_inp, user_id=target_bot_member, admin_rights=rights, rank="bot")),
                                timeout=5.0,
                            )
                            promoted_ok = True
                        except Exception:
                            pass

                    ag = [x for x in grp_bot_cfg.get("active_groups", []) if x.get("id") != cid]
                    ag.append({"id": cid, "title": title, "expires_str": exp_str})
                    grp_bot_cfg["active_groups"] = ag
                    save_json(GRP_BOT_FILE, grp_bot_cfg)
                    draw_active_gb()

                    if promoted_ok:
                        done_msg = f"✅ بات مدیریت گپ در «{title}» عضو شد و با تگ bot و تمام دسترسی‌ها ادمین شد! لذت ببرید 🎉"
                    else:
                        done_msg = f"✅ بات مدیریت گپ در «{title}» فعال شد؛ بات را در گپ ادمین کنید و لذت ببرید 🎉"
                    gb_stat.value, gb_stat.color = done_msg, "#10B981"
                    log(f"🛡️ {done_msg}", "#10B981")
                except Exception as ex:
                    gb_stat.value, gb_stat.color = f"❌ خطا: {ex}", RED_NEON
                finally:
                    confirm_gb_btn.disabled = False
                    safe_up()

            async def _rel_gb(e):
                rel_gb_btn.disabled = True
                gb_stat.value, gb_stat.color = "⏳ در حال دریافت گپ‌ها...", "#F59E0B"
                safe_up()
                try:
                    await asyncio.wait_for(fetch_dialogs(500), timeout=25.0)
                    draw_gb_groups()
                    gb_stat.value, gb_stat.color = "✅ لیست گپ‌ها به‌روز شد.", "#10B981"
                except Exception:
                    gb_stat.value, gb_stat.color = "⚠️ زمان دریافت طولانی شد؛ دوباره امتحان کنید.", "#F59E0B"
                finally:
                    rel_gb_btn.disabled = False
                    safe_up()

            confirm_gb_btn, _ = make_btn("✅ تایید، عضویت خودکار و ادمین کردن بات", _activate_group_bot, bgcolor=RED_PRIMARY, height=44)
            rel_gb_btn, _ = make_btn("🔄 بروزرسانی گپ‌ها", _rel_gb, bgcolor=RED_DARK, height=34)

            draw_gb_groups()
            draw_active_gb()
            st["on_dlg_cb"] = lambda: (draw_gb_groups(), safe_up())

            return ft.Column(spacing=8, controls=[
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                        ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text("🛡️ بات مدیریت گپ (عضویت خودکار + ادمین)", size=14, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                            rel_gb_btn,
                        ]),
                        ft.Container(
                            padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                            border_radius=ft.BorderRadius.all(10),
                            bgcolor="#0C1F1A",
                            border=ft.Border.all(1.2, "#10B981"),
                            content=ft.Text("🔒 بات مدیریت گپ: متصل و آماده", size=12, weight=ft.FontWeight.BOLD, color="#10B981"),
                        ),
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
                await fetch_dialogs(500)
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
                                    await asyncio.sleep(0.15)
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
        # تب اختصاصی آلترا ۲: فوروارد خودکار (انتخاب چنل/گپ/پی‌وی و پیام از اکانت اصلی + ارسال با اکانت فوروارد)
        # ==========================================
        # تب اختصاصی آلترا ۲: فوروارد خودکار ابری روی AutoSync (بدون برخورد سشن با گوشی)
        # ==========================================
        # تب اختصاصی آلترا ۲: فوروارد خودکار هوشمند و دائمی (سریع و بدون هنگ)
        # ==========================================
        # تب اختصاصی آلترا ۲: فوروارد خودکار با اکانت اختصاصی هر مشتری
        # ==========================================
        # تب اختصاصی آلترا ۲: فوروارد خودکار با همین اکانت اصلی شما
        # ==========================================
        def build_auto_forward():
            FWD_MAIN_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_main_acc_autofwd_cfg.json")
            user_fwd_cfg = load_json(FWD_MAIN_CFG_FILE, {
                "src_chat_id": "",
                "src_chat_title": "",
                "src_msg_id": None,
                "src_msg_preview": "",
                "interval_min": "5",
                "running": False,
            })

            st.setdefault("fwd_filter", "all")
            st.setdefault("fwd_src_id", str(user_fwd_cfg.get("src_chat_id", "")))
            st.setdefault("fwd_src_title", str(user_fwd_cfg.get("src_chat_title", "")))
            st.setdefault("fwd_src_msgs", [])
            st["fwd_running"] = bool(user_fwd_cfg.get("running", False))

            fwd_chats_col = ft.Column(spacing=4, height=135, scroll=ft.ScrollMode.AUTO)
            fwd_msgs_col = ft.Column(spacing=4, height=150, scroll=ft.ScrollMode.AUTO)

            def _fwd_sel_summary() -> str:
                if user_fwd_cfg.get("src_chat_id") and user_fwd_cfg.get("src_msg_id") is not None:
                    return f"✅ پیام انتخاب‌شده: «{user_fwd_cfg.get('src_msg_preview', 'پیام')}» در «{user_fwd_cfg.get('src_chat_title', '')}» (#{user_fwd_cfg.get('src_msg_id')})"
                return "⚠️ یک چنل، گپ یا پی‌وی از اکانت خود و سپس پیام آن را انتخاب کنید"

            sel_fwd_lbl = ft.Text(
                _fwd_sel_summary(),
                size=12,
                color="#10B981" if (user_fwd_cfg.get("src_chat_id") and user_fwd_cfg.get("src_msg_id") is not None) else "#F59E0B",
                weight=ft.FontWeight.W_600,
            )

            fwd_min_in = ft.TextField(
                label="فاصله زمانی بین هر دور فوروارد (دقیقه)",
                value=str(user_fwd_cfg.get("interval_min", "5")),
                keyboard_type=ft.KeyboardType.NUMBER,
                text_align=ft.TextAlign.LEFT,
                bgcolor=BG_INPUT,
                border_color=BORDER_ACTIVE,
                on_change=lambda e: (user_fwd_cfg.update({"interval_min": (e.control.value or "5").strip()}), save_json(FWD_MAIN_CFG_FILE, user_fwd_cfg)),
            )
            f_stat = ft.Text(
                "✅ فوروارد خودکار با همین اکانت شما فعال است." if st["fwd_running"] else "آماده شروع فوروارد خودکار در تمام گپ‌های اکانت شما",
                size=12,
                color="#10B981" if st["fwd_running"] else TEXT_MUTED,
            )

            def set_fs(t: str, col: str = "#10B981"):
                st["fwd_status"] = t; f_stat.value, f_stat.color = t, col; up_ctrl(f_stat)

            def draw_fwd_chats():
                fwd_chats_col.controls.clear()
                flt = st.get("fwd_filter", "all")
                main_items = st.get("dialogs", [])
                if not main_items:
                    msg = "⏳ در حال دریافت لیست چت‌های اکانت..." if st.get("dialogs_loading") else "روی «🔄 دریافت چت‌ها» بزنید."
                    fwd_chats_col.controls.append(ft.Text(msg, size=11, color=TEXT_MUTED))
                    return

                def _match_flt(k: str) -> bool:
                    if flt == "all":
                        return True
                    if flt == "pv":
                        return k in ("pv", "user")
                    return k == flt

                items = [x for x in main_items if _match_flt(x.get("kind", "group"))]
                if not items:
                    fwd_chats_col.controls.append(ft.Text("موردی در این دسته یافت نشد.", size=11, color=TEXT_MUTED))
                    return
                icons = {"channel": "📢", "group": "👥", "pv": "👤", "user": "👤"}
                for it in items[:1000]:
                    cid, title, kind = str(it["id"]), it["title"], it.get("kind", "group")
                    sel = str(st.get("fwd_src_id", "")) == cid
                    fwd_chats_col.controls.append(ft.Container(
                        padding=ft.Padding.symmetric(horizontal=8, vertical=6),
                        border_radius=ft.BorderRadius.all(8),
                        ink=True,
                        bgcolor="#0C1F1A" if sel else BG_INPUT,
                        border=ft.Border.all(1.5 if sel else 1, "#10B981" if sel else BORDER_CRIMSON),
                        on_click=bind_async(_pick_fwd_chat, it),
                        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text(f"{icons.get(kind, '💬')} {title}", size=12, weight=ft.FontWeight.W_600, color=TEXT_WHITE, expand=True, max_lines=1),
                            ft.Text("✅ انتخاب‌شده" if sel else "مشاهده پیام‌ها", size=11, color="#10B981" if sel else "#64748B"),
                        ]),
                    ))

            def draw_fwd_msgs():
                fwd_msgs_col.controls.clear()
                msgs = st.get("fwd_src_msgs", [])
                if not msgs:
                    fwd_msgs_col.controls.append(ft.Text("روی یک چنل، گپ یا پی‌وی بزنید تا پیام‌هایش نمایش داده شود.", size=11, color=TEXT_MUTED))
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
                rel_fwd_b.disabled = True
                set_fs("⏳ در حال دریافت لیست چت‌های اکانت...", "#F59E0B")
                safe_up()
                try:
                    await asyncio.wait_for(_v3x_950_bg_all_for_send(_orig_fetch_dialogs, get_client()), timeout=25.0)
                    draw_fwd_chats()
                    set_fs(f"✅ {len(st.get('dialogs', []))} چنل، گپ و پی‌وی دریافت شد.", "#10B981")
                except Exception:
                    set_fs("⚠️ زمان دریافت طولانی شد؛ دوباره امتحان کنید.", "#F59E0B")
                finally:
                    rel_fwd_b.disabled = False
                    safe_up()

            async def _pick_fwd_chat(e, chat_item: dict):
                cid_str = str(chat_item["id"])
                title = chat_item["title"]
                st["fwd_src_id"] = cid_str
                st["fwd_src_title"] = title
                draw_fwd_chats()
                set_fs(f"⏳ در حال دریافت پیام‌های اخیر «{title}»...", "#F59E0B")
                safe_up()

                parsed_msgs = []
                try:
                    main_cli = _V3X_950_SmartForwardProxy(get_client())
                    await ensure_online(main_cli, False)
                    info = st["dialog_entities"].get(cid_str, {})
                    p_main = info.get("input") or info.get("entity") or (int(cid_str) if cid_str.lstrip("-").isdigit() else cid_str)
                    raw_msgs = await to_list(main_cli.get_messages(p_main, limit=1000), timeout=8.0)
                    for m in raw_msgs[:1000]:
                        mid = getattr(m, "id", None) if not isinstance(m, dict) else m.get("id")
                        if mid is None:
                            continue
                        txt = (getattr(m, "text", None) or getattr(m, "message", None)) if not isinstance(m, dict) else (m.get("text") or m.get("message"))
                        if not txt:
                            media = getattr(m, "media", None) if not isinstance(m, dict) else m.get("media")
                            txt = "📎 پیام رسانه‌ای / فایل / استیکر" if media else "پیام بدون متن"
                        prev = " ".join(str(txt).split())[:55]
                        parsed_msgs.append({"id": mid, "preview": prev})
                except Exception as ex:
                    set_fs(f"❌ خطا در دریافت پیام‌ها: {ex}", RED_NEON)
                    safe_up()
                    return

                st["fwd_src_msgs"] = parsed_msgs
                draw_fwd_msgs()
                if parsed_msgs:
                    set_fs(f"✅ {len(parsed_msgs)} پیام اخیر از «{title}» دریافت شد؛ روی پیام دلخواه بزنید.", "#10B981")
                else:
                    set_fs(f"⚠️ پیامی در «{title}» یافت نشد.", "#F59E0B")
                safe_up()

            async def _pick_fwd_msg(e, msg_item: dict):
                user_fwd_cfg.update({
                    "src_chat_id": str(st.get("fwd_src_id", "")),
                    "src_chat_title": str(st.get("fwd_src_title", "")),
                    "src_msg_id": msg_item["id"],
                    "src_msg_preview": msg_item["preview"],
                })
                save_json(FWD_MAIN_CFG_FILE, user_fwd_cfg)
                sel_fwd_lbl.value = _fwd_sel_summary()
                sel_fwd_lbl.color = "#10B981"
                draw_fwd_msgs()
                set_fs("✅ پیام انتخاب شد! روی «🚀 شروع فوروارد خودکار» بزنید.", "#10B981")
                safe_up()

            async def _main_account_autofwd_worker():
                _me = asyncio.current_task()
                _prev_fwd_task = st.get("_fwd_task")
                if _prev_fwd_task is not None and not _prev_fwd_task.done() and _prev_fwd_task is not _me:
                    return
                st["_fwd_task"] = _me
                cycle = 0
                try:
                  while st.get("fwd_running"):
                    try:
                        cli = _V3X_950_SmartForwardProxy(get_client())
                        await ensure_online(cli, False)
                        src_cid = str(user_fwd_cfg.get("src_chat_id") or "").strip()
                        src_mid = int(user_fwd_cfg.get("src_msg_id"))

                        if not st.get("dialogs"):
                            await _v3x_950_bg_all_for_send(_orig_fetch_dialogs, get_client())

                        info = st["dialog_entities"].get(src_cid, {})
                        src_peer = info.get("input") or info.get("entity") or await resolve_peer(cli, src_cid)

                        msg_obj = None
                        try:
                            m_res = await to_list(cli.get_messages(src_peer, ids=[src_mid]), timeout=8.0)
                            msg_obj = m_res[0] if m_res else None
                        except Exception:
                            msg_obj = None

                        group_items = [x for x in st.get("dialogs", []) if x.get("kind") == "group" and str(x.get("id")) != src_cid]
                        sent_ok = 0
                        for g_it in group_items:
                            if not st.get("fwd_running"):
                                break
                            gid_s = str(g_it["id"])
                            g_info = st["dialog_entities"].get(gid_s, {})
                            g_peer = g_info.get("input") or g_info.get("entity") or (int(gid_s) if gid_s.lstrip("-").isdigit() else gid_s)
                            try:
                                # خود _smart_send برای هر تلاش timeout دارد و در انتظار FloodWait
                                # با fwd_running قابل توقف است؛ timeout بیرونی FloodWait را وسط
                                # انتظار لغو می‌کرد و باعث می‌شد پیام بعدی هم بلافاصله رد شود.
                                if msg_obj is not None:
                                    await cli.forward_messages(g_peer, msg_obj)
                                else:
                                    await cli.forward_messages(g_peer, src_mid, src_peer)
                                if not st.get("fwd_running"):
                                    break
                                sent_ok += 1
                            except Exception as ex_g:
                                err_l = str(ex_g).lower()
                                w_m = re.search(r"(?:wait of|flood_wait[_ ]?)\s*(\d+)", err_l)
                                if w_m or type(ex_g).__name__.lower().startswith("floodwait"):
                                    await asyncio.sleep(0.15)
                                elif any(k in err_l for k in ("disconnect", "broken", "reset", "closed", "socket")):
                                    await ensure_online(cli, True)
                                    cli = _V3X_950_SmartForwardProxy(get_client())
                            await asyncio.sleep(0.5)

                        cycle += 1
                        set_fs(f"✅ دور {cycle}: پیام با اکانت شما در {sent_ok}/{len(group_items)} گپ فوروارد شد.", "#10B981")
                    except Exception as ex_loop:
                        set_fs(f"⚠️ تلاش مجدد فوروارد: {ex_loop}", "#F59E0B")

                    mins_wait = max(1, int((user_fwd_cfg.get("interval_min") or "5").strip()))
                    for _ in range(mins_wait * 60):
                        if not st.get("fwd_running"):
                            break
                        await asyncio.sleep(1.0)
                finally:
                    if st.get("_fwd_task") is _me:
                        st["_fwd_task"] = None

            async def _tog_fwd(e):
                if st["fwd_running"]:
                    st["fwd_running"] = False
                    user_fwd_cfg["running"] = False
                    save_json(FWD_MAIN_CFG_FILE, user_fwd_cfg)
                    fl_lbl.value, fbtn.bgcolor = "🚀 شروع فوروارد خودکار", RED_PRIMARY
                    set_fs("⛔ فوروارد خودکار متوقف شد.", "#F59E0B")
                    safe_up()
                    return

                _old_ft = st.get("_fwd_task")
                if _old_ft is not None and not _old_ft.done():
                    set_fs("⏳ در حال توقف دور قبلی فوروارد؛ چند لحظه صبر کنید...", "#F59E0B")
                    safe_up()
                    return

                src_cid = str(user_fwd_cfg.get("src_chat_id") or "").strip()
                src_mid = user_fwd_cfg.get("src_msg_id")
                if not src_cid or src_mid is None:
                    set_fs("❌ ابتدا یک چنل، گپ یا پی‌وی و سپس یک پیام از اکانت خود انتخاب کنید!", RED_NEON)
                    safe_up()
                    return

                try:
                    mins = max(1, int((fwd_min_in.value or "5").strip()))
                except ValueError:
                    mins = 5

                st["fwd_running"] = True
                user_fwd_cfg["interval_min"] = str(mins)
                user_fwd_cfg["running"] = True
                save_json(FWD_MAIN_CFG_FILE, user_fwd_cfg)
                fl_lbl.value, fbtn.bgcolor = "⛔ توقف فوروارد خودکار", RED_DARK
                set_fs(f"🚀 فوروارد خودکار با اکانت شما شروع شد (هر {mins} دقیقه)...", "#10B981")
                log(f"🔄 فوروارد خودکار با اکانت شما فعال شد (هر {mins} دقیقه) ✅", "#10B981")
                safe_up()
                st["_fwd_task"] = asyncio.create_task(_main_account_autofwd_worker())

            if st.get("fwd_running") and not st.get("_fwd_autoresumed"):
                _autofw_t = st.get("_fwd_task")
                if _autofw_t is None or _autofw_t.done():
                    st["_fwd_autoresumed"] = True
                    st["_fwd_task"] = asyncio.create_task(_main_account_autofwd_worker())

            rel_fwd_b, _ = make_btn("🔄 دریافت چت‌ها", _load_fwd_dialogs, bgcolor=RED_DARK, height=34)
            flt_all_b, _ = make_btn("همه", bind_async(_set_fwd_flt, "all"), bgcolor=BG_INPUT, height=32, expand=True)
            flt_ch_b, _ = make_btn("📢 کانال", bind_async(_set_fwd_flt, "channel"), bgcolor=BG_INPUT, height=32, expand=True)
            flt_gr_b, _ = make_btn("👥 گپ", bind_async(_set_fwd_flt, "group"), bgcolor=BG_INPUT, height=32, expand=True)
            flt_pv_b, _ = make_btn("👤 پی‌وی", bind_async(_set_fwd_flt, "pv"), bgcolor=BG_INPUT, height=32, expand=True)

            draw_fwd_chats()
            draw_fwd_msgs()

            fbtn, fl_lbl = make_btn(
                "⛔ توقف فوروارد خودکار" if st["fwd_running"] else "🚀 شروع فوروارد خودکار",
                _tog_fwd,
                bgcolor=RED_DARK if st["fwd_running"] else RED_PRIMARY,
                height=46,
            )
            return ft.Column(spacing=8, controls=[
                ft.Container(
                    bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
           build_af_ld_like_am(), ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                            ft.Text("👑 فوروارد خودکار با اکانت شما", size=14, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                            rel_fwd_b,
                        ]),
                        ft.Container(
                            padding=ft.Padding.symmetric(horizontal=10, vertical=6),
                            border_radius=ft.BorderRadius.all(10),
                            bgcolor="#0C1F1A",
                            border=ft.Border.all(1.2, "#10B981"),
                            content=ft.Text("🔒 متصل به اکانت اصلی شما (آماده فوروارد در تمام گپ‌ها)", size=12, weight=ft.FontWeight.BOLD, color="#10B981"),
                        ),
                        ft.Row(spacing=4, controls=[flt_all_b, flt_ch_b, flt_gr_b, flt_pv_b]),
                        fwd_chats_col,
                        ft.Text("📩 پیام‌های اخیر اکانت شما (روی پیام دلخواه بزنید):", size=12, color=TEXT_MUTED),
                        fwd_msgs_col,
                        sel_fwd_lbl,
                        fwd_min_in,
                        fbtn,
                        f_stat,
                    ]),
                ),
            ])

        # ==========================================
        def build_clock():
            lsl = ft.Text(f"🕒 آخرین همگام‌سازی: {st['last_clock_sync_str']}", size=12, color="#10B981")
            cc, cr = make_toggle("⏰ ساعت افق تهران کنار اسم", "لمس کنید تا روشن یا خاموش شود", bool(clock_cfg.get("enabled", False)), lambda v: (clock_cfg.update({"enabled": v}), save_json(_active_paths()[2], clock_cfg), safe_up()))
            bc, br = make_toggle("🔒 سرویس ضدخواب اندروید", "فعال نگه داشتن ساعت و قابلیت‌های ویژه در پس‌زمینه و قفل صفحه", bool(clock_cfg.get("bg_keep_alive", True)), lambda v: (clock_cfg.update({"bg_keep_alive": v}), save_json(_active_paths()[2], clock_cfg), notify_android("start" if (v or _special_any_active()) else "stop"), safe_up()))
            bfi = ft.TextField(label="نام اصلی (بدون ساعت)", value=clock_cfg.get("base_first", ""), bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)
            bli = ft.TextField(label="نام خانوادگی (اختیاری)", value=clock_cfg.get("base_last", ""), bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)
            spi = ft.TextField(label="جداکننده", value=clock_cfg.get("sep", "|"), bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)
            sty = {"v": clock_cfg.get("style", "bold"), "p": clock_cfg.get("target_field", "first")}

            async def _fetch_nm(e):
                try:
                    async with clk_lock: await ensure_online(c); me = await asyncio.wait_for(c.get_me(), timeout=7.0)
                    bf, bl = strip_clock(getattr(me, "first_name", "") or ""), strip_clock(getattr(me, "last_name", "") or "")
                    bfi.value, bli.value = bf, bl; clock_cfg.update({"base_first": bf, "base_last": bl}); save_json(_active_paths()[2], clock_cfg); log(f"نام دریافت شد: {bf} {bl}".strip(), "#10B981"); safe_up()
                except Exception as ex: log(f"خطا: {ex}", RED_NEON)

            async def _ap(e):
                bf, bl = strip_clock(bfi.value or ""), strip_clock(bli.value or "")
                if not bf and not bl:
                    try:
                        async with clk_lock: me = await asyncio.wait_for(c.get_me(), timeout=7.0)
                        bf, bl = strip_clock(getattr(me, "first_name", "") or ""), strip_clock(getattr(me, "last_name", "") or ""); bfi.value, bli.value = bf, bl
                    except Exception: pass
                clock_cfg.update({"enabled": cr["val"], "bg_keep_alive": br["val"], "base_first": bf, "base_last": bl, "style": sty["v"], "target_field": sty["p"], "sep": (spi.value or "|").strip()})
                save_json(_active_paths()[2], clock_cfg); notify_android("start" if br["val"] else "stop"); st["last_clock_min"] = ""
                if cr["val"]: await sync_clock(c, True); lsl.value = f"🕒 آخرین همگام‌سازی: {st['last_clock_sync_str']}"
                else:
                    async with clk_lock: await apply_profile_name(c, bf or "User", bl)
                    log("ساعت غیرفعال شد ✅", RED_LIGHT)
                safe_up()

            if sty["v"] not in _V3X_CLOCK_FONTS:
                sty["v"] = "bold"
            font_btns = {}
            async def _sty(e, v: str):
                sty["v"] = v
                for _fk, _fb in font_btns.items():
                    _fb.bgcolor = RED_PRIMARY if _fk == v else BG_INPUT
                fonts_toggle_lbl.value = f"🔤 فونت ساعت: {format_clock(v)}  (برای دیدن لیست فونت‌ها بزن)"
                safe_up()
            async def _pos(e, p: str):
                sty["p"] = p; pf.bgcolor, pl.bgcolor = (RED_PRIMARY if p == "first" else BG_INPUT), (RED_PRIMARY if p == "last" else BG_INPUT); safe_up()
            async def _bat(e): notify_android("battery")

            _font_keys = list(_V3X_CLOCK_FONTS.keys())
            _font_rows = []
            for _fi in range(0, len(_font_keys), 3):
                _row = []
                for _fk in _font_keys[_fi:_fi + 3]:
                    _fb, _ = make_btn(format_clock(_fk), bind_async(_sty, _fk), bgcolor=RED_PRIMARY if sty["v"] == _fk else BG_INPUT, height=36, expand=True)
                    font_btns[_fk] = _fb
                    _row.append(_fb)
                _font_rows.append(ft.Row(spacing=5, controls=_row))
            fonts_box = ft.Column(spacing=5, visible=False, controls=[ft.Text("فونت ساعت را از لیست عددها انتخاب کن، بعد «ذخیره و اعمال ساعت» را بزن:", size=11, color=TEXT_MUTED)] + _font_rows)
            fonts_toggle_btn, fonts_toggle_lbl = make_btn(f"🔤 فونت ساعت: {format_clock(sty['v'])}  (برای دیدن لیست فونت‌ها بزن)", lambda e: (setattr(fonts_box, "visible", not fonts_box.visible), safe_up()), bgcolor=BG_INPUT, height=40)
            pf, _ = make_btn("کنار اسم", bind_async(_pos, "first"), bgcolor=RED_PRIMARY if sty["p"] == "first" else BG_INPUT, height=34, expand=True)
            pl, _ = make_btn("کنار فامیل", bind_async(_pos, "last"), bgcolor=RED_PRIMARY if sty["p"] == "last" else BG_INPUT, height=34, expand=True)
            gn, _ = make_btn("📥 خواندن اسم فعلی من", _fetch_nm, bgcolor=RED_DARK, height=36); ap, _ = make_btn("💾 ذخیره و اعمال ساعت", _ap, height=44); bt, _ = make_btn("🔋 حذف محدودیت باتری گوشی", _bat, bgcolor=BG_INPUT, color="#F59E0B", height=36)
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[ft.Text("⏰ ساعت افق تهران کنار اسم", size=15, weight=ft.FontWeight.BOLD), lsl, cc, bc, bt, gn, bfi, bli, spi, fonts_toggle_btn, fonts_box, ft.Row(spacing=5, controls=[pf, pl]), ap]))

        # ==========================================
        # تب اختصاصی آلترا ۳: قابلیت‌های ویژه
        # ==========================================
        def build_special_features():
            cfg = _v3x_edit_msg_sanitize(edit_msg_cfg)

            def _title(t):
                return ft.Text(t, size=14, weight=ft.FontWeight.BOLD, color="#F59E0B")
            def _explain(t):
                return ft.Text(t, size=11, color=TEXT_MUTED)

            # ---- ادیت پیام ----
            def _edit_status_text():
                if edit_msg_cfg.get("enabled"):
                    return f"روشن است ✅ | هر پیام {edit_msg_cfg['edit_count']} ادیت | فاصله هر ادیت {edit_msg_cfg['edit_interval_sec']} ثانیه | انجام‌شده: {int(st.get('edit_msg_done', 0))}"
                return "خاموش است؛ روشنش کن تا هر پیامی که خودت در چت‌ها می‌فرستی خودکار ادیت شود."
            edit_status = ft.Text(_edit_status_text(), size=12, color=TEXT_MUTED)
            count_in = ft.TextField(label="تعداد ادیت برای هر پیام (پیش‌فرض ۵)", value=str(cfg["edit_count"]), keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.CENTER, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, expand=True)
            speed_in = ft.TextField(label="سرعت ادیت: فاصله بین هر ادیت (ثانیه)", value=str(cfg["edit_interval_sec"]), hint_text="0.5", text_align=ft.TextAlign.CENTER, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, expand=True)

            def _apply_edit_fields():
                edit_msg_cfg.update({
                    "edit_count": _v3x_edit_msg_parse_number(count_in.value, 5),
                    "edit_interval_sec": _v3x_edit_msg_parse_number(speed_in.value, 0.5),
                })
                _save_edit_msg_cfg()
                count_in.value = str(edit_msg_cfg["edit_count"])
                speed_in.value = str(edit_msg_cfg["edit_interval_sec"])
                return edit_msg_cfg

            def _edit_toggle(v):
                _apply_edit_fields()
                edit_msg_cfg["enabled"] = bool(v)
                _save_edit_msg_cfg()
                if v:
                    _activate_special_now(get_client())
                edit_status.value = _edit_status_text()
                log("✏️ ادیت پیام روشن شد ✅" if v else "✏️ ادیت پیام خاموش شد", "#10B981" if v else RED_LIGHT)
                safe_up()

            edit_card, edit_ref = make_toggle("✏️ ادیت خودکار پیام", "هر پیامی که خودت در پی‌وی یا گپ بفرستی؛ ادیت‌های میانی فقط جمله‌های تعیین‌شده هستند (بدون متن اصلی) و ادیت آخر دقیقاً متن اصلی را برمی‌گرداند", bool(cfg["enabled"]), _edit_toggle)

            async def _save_edit(e):
                _apply_edit_fields()
                edit_msg_cfg["enabled"] = bool(edit_ref["val"])
                _save_edit_msg_cfg()
                if edit_msg_cfg["enabled"]:
                    _activate_special_now(get_client())
                edit_status.value = _edit_status_text()
                log("✏️ تنظیمات ادیت پیام ذخیره شد ✅", "#10B981")
                safe_up()
            save_edit_btn, _ = make_btn("💾 ذخیره تنظیمات ادیت پیام", _save_edit, height=44)

            # ---- قلب رنگی ----
            def _heart_toggle(v):
                _apply_edit_fields()
                edit_msg_cfg["heart_enabled"] = bool(v)
                _save_edit_msg_cfg()
                if v:
                    _activate_special_now(get_client())
                log("❤️ قلب رنگی روشن شد ✅" if v else "❤️ قلب رنگی خاموش شد", "#10B981" if v else RED_LIGHT)
                safe_up()
            heart_card, heart_ref = make_toggle("❤️ قلب رنگی", "در پی‌وی و گپ؛ قلب ساده با رنگ‌های RGB با سرعت متعادل می‌چرخد تا تیکش را خاموش کنی", bool(cfg["heart_enabled"]), _heart_toggle)

            # ---- انمی ----
            def _enemy_status_text():
                enemies = enemy_cfg.get("enemies", {})
                if not enemies:
                    return "هنوز انمی مشخص نشده است."
                lines = [f"• {v.get('name') or k} (🆔 {k})" for k, v in enemies.items()]
                return "انمی‌های مشخص‌شده:\n" + "\n".join(lines)
            enemy_status = ft.Text(_enemy_status_text(), size=12, color=TEXT_MUTED)
            enemy_msgs_in = ft.TextField(label="افزودن پیام برای جواب به انمی (هر پیام در یک خط)", value="\n".join(enemy_cfg.get("reply_messages", [])), multiline=True, min_lines=2, max_lines=4, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)

            def _apply_enemy_fields():
                enemy_cfg["reply_messages"] = (enemy_msgs_in.value or "").splitlines()
                _save_enemy_cfg()
                enemy_msgs_in.value = "\n".join(enemy_cfg.get("reply_messages", []))
                enemy_status.value = _enemy_status_text()
                return enemy_cfg

            def _enemy_toggle(v):
                _apply_enemy_fields()
                enemy_cfg["enabled"] = bool(v)
                _save_enemy_cfg()
                if v:
                    _activate_special_now(get_client())
                enemy_status.value = _enemy_status_text()
                log("⚔️ انمی روشن شد ✅" if v else "⚔️ انمی خاموش شد", "#10B981" if v else RED_LIGHT)
                safe_up()
            enemy_card, enemy_ref = make_toggle("⚔️ انمی", "با ریپلای و نوشتن «افزودن انمی» طرف را مشخص کن", bool(enemy_cfg.get("enabled")), _enemy_toggle)

            async def _save_enemy(e):
                _apply_enemy_fields()
                enemy_cfg["enabled"] = bool(enemy_ref["val"])
                _save_enemy_cfg()
                if enemy_cfg["enabled"]:
                    _activate_special_now(get_client())
                enemy_status.value = _enemy_status_text()
                log("⚔️ پیام‌های جواب انمی ذخیره شد ✅", "#10B981")
                safe_up()
            save_enemy_btn, _ = make_btn("💾 ذخیره پیام‌های انمی", _save_enemy, height=44)

            async def _clear_enemies(e):
                enemy_cfg["enemies"] = {}
                _save_enemy_cfg()
                enemy_status.value = _enemy_status_text()
                log("⚔️ لیست انمی‌ها پاک شد", RED_LIGHT)
                safe_up()
            clear_enemy_btn, _ = make_btn("🗑️ پاک کردن لیست انمی‌ها", _clear_enemies, bgcolor=BG_INPUT, color=RED_LIGHT, height=38)

            # ---- آفلاین مود ----
            def _pairs_status_text():
                pairs = offline_cfg.get("pairs", [])
                if not pairs:
                    return "هنوز پاسخ آفلاینی ذخیره نشده است."
                return "پاسخ‌های ذخیره‌شده:\n" + "\n".join(f"• {p['trigger']} ← {p['response']}" for p in pairs)
            pairs_status = ft.Text(_pairs_status_text(), size=12, color=TEXT_MUTED)
            trigger_in = ft.TextField(label="افزودن پیام ورودی (مثلاً: سلام)", bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, expand=True)
            response_in = ft.TextField(label="افزودن جواب خودکار (مثلاً: من نیستم)", bgcolor=BG_INPUT, border_color=BORDER_CRIMSON, expand=True)

            def _offline_toggle(v):
                offline_cfg["enabled"] = bool(v)
                _save_offline_cfg()
                if v:
                    _activate_special_now(get_client())
                log("🌙 آفلاین مود روشن شد ✅" if v else "🌙 آفلاین مود خاموش شد", "#10B981" if v else RED_LIGHT)
                safe_up()
            offline_card, offline_ref = make_toggle("🌙 آفلاین مود", "جواب خودکار به پیام‌های مشخص، حتی وقتی نیستی", bool(offline_cfg.get("enabled")), _offline_toggle)

            async def _add_pair(e):
                trigger = (trigger_in.value or "").strip()
                response = (response_in.value or "").strip()
                if not trigger or not response:
                    log("🌙 هر دو قسمت پیام ورودی و جواب را پر کن", RED_NEON)
                    safe_up()
                    return
                pairs = [p for p in offline_cfg.get("pairs", []) if _v3x_special_normalize(p.get("trigger")) != _v3x_special_normalize(trigger)]
                pairs.append({"trigger": trigger, "response": response})
                offline_cfg["pairs"] = pairs
                offline_cfg["enabled"] = bool(offline_ref["val"])
                _save_offline_cfg()
                if offline_cfg["enabled"]:
                    _activate_special_now(get_client())
                trigger_in.value = ""
                response_in.value = ""
                pairs_status.value = _pairs_status_text()
                log("🌙 پاسخ آفلاین ذخیره شد ✅", "#10B981")
                safe_up()
            add_pair_btn, _ = make_btn("➕ افزودن پاسخ آفلاین", _add_pair, height=44)

            async def _clear_pairs(e):
                offline_cfg["pairs"] = []
                _save_offline_cfg()
                pairs_status.value = _pairs_status_text()
                log("🌙 پاسخ‌های آفلاین پاک شد", RED_LIGHT)
                safe_up()
            clear_pairs_btn, _ = make_btn("🗑️ پاک کردن پاسخ‌های آفلاین", _clear_pairs, bgcolor=BG_INPUT, color=RED_LIGHT, height=38)

            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                ft.Text("👑 قابلیت‌های ویژه (ویژه آلترا)", size=15, weight=ft.FontWeight.BOLD, color="#F59E0B"),
                _title("✏️ ادیت پیام"),
                edit_card,
                _explain("توضیح: در پی‌وی و گپ کار می‌کند. هر ادیت متن اصلی + یکی از جمله‌های «خامنه ای کسکشه / خامنه کیری / سلام خ / سلم / دلام ارجیبی» به ترتیب است و ادیت آخر دقیقاً متن اصلی خودت می‌شود. با تعداد ۵، چهار جمله اول می‌آید و ادیت پنجم متن اصلی است؛ اگر می‌خواهی هر ۵ جمله بیاید تعداد را ۶ بگذار. اولین ادیت فوراً و بدون مکث (کمتر از یک‌صدم ثانیه) بعد از ارسال پیام شروع می‌شود و ادیت‌های بعدی با فاصله‌ای که تعیین می‌کنی انجام می‌شوند؛ تعداد و سرعت هیچ سقفی ندارند. پیام‌های ارسال چندتایی و توربو ادیت نمی‌شوند."),
                ft.Row(spacing=6, controls=[count_in, speed_in]),
                save_edit_btn,
                edit_status,
                _title("❤️ قلب رنگی"),
                heart_card,
                _explain("توضیح: در پی‌وی و گپ کار می‌کند؛ وقتی روشن باشد، هر پیامی که می‌فرستی فوراً و بدون مکث (کمتر از یک‌صدم ثانیه) یک قلب ساده می‌گیرد و رنگ قلب مثل RGB دائمی هر حدود ۰٫۲ ثانیه یک رنگ عوض می‌کند و بلافاصله فعال می‌شود و تمام نمی‌شود؛ فقط وقتی متوقف می‌شود که تیک قلب رنگی را خاموش کنی، آن‌وقت قلب قرمز می‌ماند. هیچ صف یا انتظار FloodWait بین قابلیت‌ها وجود ندارد؛ انمی، آفلاین و ادیت همان لحظه اجرا می‌شوند. روی همه پیام‌های تو هم‌زمان می‌چرخد."),
                _title("⚔️ انمی"),
                enemy_card,
                _explain("توضیح: در گپ روی پیام طرف ریپلای کن و بنویس «افزودن انمی»؛ برنامه روی پیام خودت ریپلای می‌زند، می‌نویسد انمی مشخص شد و آیدی طرف را نشان می‌دهد. در پی‌وی بدون ریپلای هم می‌توانی بنویسی. برای حذف، روی پیام طرف ریپلای کن و بنویس «حذف انمی» تا برنامه بگوید انمی حذف شد و آیدی را نشان دهد. بعد از آن هر پیامی که انمی در گپ یا پی‌وی بدهد، برنامه روی پیامش ریپلای می‌زند و یکی از پیام‌های ذخیره‌شده زیر را می‌گوید. به تک‌تک پیام‌هایش جواب داده می‌شود، حتی اگر تندتند پیام بدهد؛ هیچ سقفی ندارد."),
                enemy_msgs_in,
                save_enemy_btn,
                enemy_status,
                clear_enemy_btn,
                _title("🌙 آفلاین مود"),
                offline_card,
                _explain("توضیح: در قسمت اول پیام ورودی و در قسمت دوم جواب را بنویس و «افزودن پاسخ آفلاین» را بزن؛ مثلاً ورودی «سلام» و جواب «من نیستم». وقتی روشن باشد، در پی‌وی هرکس آن پیام را بگوید برنامه خودکار روی پیامش ریپلای می‌زند و جواب ذخیره‌شده را می‌گوید. در گپ فقط وقتی جواب می‌دهد که روی پیام تو ریپلای کرده باشند و همان متن را نوشته باشند. می‌توانی چند پاسخ مختلف ذخیره کنی؛ همه ذخیره می‌مانند و نمی‌پرند."),
                trigger_in,
                response_in,
                add_pair_btn,
                pairs_status,
                clear_pairs_btn,
            ]))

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
                tabs_map["special"] = build_special_features
            cur = st["active_tab"] if st["active_tab"] in tabs_map else "chats"
            body_host.controls.append(tabs_map[cur]())

        async def _sw(e, nm: str):
            if nm in ("kick", "auto_fwd", "special") and not is_ultra:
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
                if f.startswith(os.path.basename(SESSION_PATH)) or f.startswith(os.path.basename(TG_SESSION_PATH)):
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
            ft.Container(bgcolor=BG_CARD, padding=10, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, "#F59E0B" if is_ultra else BORDER_ACTIVE), content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Row(spacing=6, controls=[ft.Text(plan_title, size=16, weight=ft.FontWeight.BOLD, color="#F59E0B" if is_ultra else RED_NEON), conn_badge]), ft.Row(spacing=2, controls=[make_btn("🔄 پلتفرم", lambda e: show_platform_selector(), color=RED_LIGHT, kind="text")[0], ob])])),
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
            b7, _ = make_btn("👑 قابلیت‌های ویژه", bind_async(_sw, "special"), bgcolor=BG_INPUT, height=38, expand=True)
            nav["special"] = b7
            top_controls.append(ft.Row(spacing=5, controls=[b7]))

        render_tab()
        top_controls.extend([
            body_host,
            ft.Container(bgcolor=BG_CARD, padding=10, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=4, controls=[ft.Text("📜 گزارش عملکرد", size=12, color=RED_LIGHT), logs])),
            footer_box(),
        ])
        page.add(*top_controls)
        safe_up(); notify_android("start" if (clock_cfg.get("bg_keep_alive", True) or _special_any_active()) else "stop"); asyncio.create_task(fetch_dialogs())

    saved_data = load_json(LIC_FILE, {})
    saved = str(saved_data.get("key", "")).strip()
    if saved:
        cached_plan = str(saved_data.get("plan") or "").strip().lower()
        if cached_plan in ("pro", "ultra"):
            st["plan"] = cached_plan
            await after_lic()
            async def _bg_verify_license():
                try:
                    s, m, _, u, plan = await check_license(saved, did)
                    if s == "OUTDATED":
                        show_update(m, u)
                    elif s == "OK":
                        if plan != st.get("plan"):
                            st["plan"] = plan
                        save_json(LIC_FILE, {"key": saved, "plan": plan})
                    elif s == "ERROR" and "اینترنت" not in m and "اتصال" not in m:
                        try: os.remove(LIC_FILE)
                        except Exception: pass
                        show_license(m)
                except Exception:
                    pass
            asyncio.create_task(_bg_verify_license())
            return
        page.controls.clear()
        page.add(ft.Container(bgcolor=BG_CARD, padding=20, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.2, BORDER_ACTIVE), content=ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Text("V3X SELFBOT", size=22, weight=ft.FontWeight.BOLD, color=RED_NEON), ft.Text("⏳ در حال بررسی لایسنس و ورود سریع...", size=13, color=TEXT_MUTED)])))
        safe_up()
        s, m, _, u, plan = await check_license(saved, did)
        if s == "OUTDATED": show_update(m, u); return
        if s == "OK":
            st["plan"] = plan
            save_json(LIC_FILE, {"key": saved, "plan": plan})
            await after_lic(); return
        if "اینترنت" not in m and "اتصال" not in m:
            try: os.remove(LIC_FILE)
            except Exception: pass
        show_license(m); return
    show_license()


# === V3X_OTA_HOT_UPDATE_BEGIN ===
def _v3x_run_ota_if_available():
    """بررسی غیرمسدودکننده OTA در پس‌زمینه (بدون توقف یا هنگ در باز شدن برنامه)"""
    try:
        if os.environ.get("V3X_OTA_ACTIVE") == "1":
            return
        import threading as _ota_thr
        def _bg_fetch():
            try:
                time.sleep(6.0)  # OTA فقط بعد از باز شدن کامل پنجره و اتصال اولیه
                import ssl as _ota_ssl
                ctx = _ota_ssl._create_unverified_context()
                cache_p = os.path.join(STORAGE_DIR, "v3x_ota_cached.py")
                ota_url = "https://raw.githubusercontent.com/krymyhady314-alt/selfbot/main/ota_patch.py"
                req = urllib.request.Request(ota_url, headers={"User-Agent": "V3X-OTA/9.6.0"})
                with urllib.request.urlopen(req, timeout=5.0, context=ctx) as resp:
                    if resp.status == 200:
                        txt = resp.read().decode("utf-8", errors="ignore")
                        if "# V3X_OTA_ENABLE" in txt and len(txt.strip()) > 120:
                            compile(txt, "ota_patch.py", "exec")
                            open(cache_p, "w", encoding="utf-8").write(txt)
            except Exception:
                pass
        _ota_thr.Thread(target=_bg_fetch, daemon=True).start()
    except Exception:
        pass

_v3x_run_ota_if_available()
# === V3X_OTA_HOT_UPDATE_END ===

if hasattr(ft, "run"): ft.run(main)
else: ft.app(target=main)
# END_OF_V3X_MAIN
