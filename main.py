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

APP_VERSION, WEBSITE_URL, LICENSE_URL, CREATOR_ID = "5.4.0", "https://v3xsys.pages.dev/", "https://selfbot-license.krymyhady314.workers.dev", "@V3XSYS"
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

import asyncio
import os
import re
import time
import random
from splusthon import SoroushClient, events, utils
from splusthon.tl.types import ChannelParticipantsAdmins, MessageEntityMentionName, InputMessageEntityMentionName, InputUser, ChannelParticipantAdmin, ChannelParticipantCreator, ChatParticipantAdmin, ChatParticipantCreator
from splusthon.tl.functions.users import GetFullUserRequest
from splusthon.tl.functions.channels import GetParticipantRequest
from splusthon.tl.functions.messages import UpdatePinnedMessageRequest, GetFullChatRequest, DeleteHistoryRequest
import hashlib
import math
from splusthon.tl.functions.upload import SaveFilePartRequest
from splusthon.tl.functions.help import GetConfigRequest
from splusthon.tl.functions.messages import SendMediaRequest
from splusthon.tl.types import InputFile, InputMediaUploadedDocument, DocumentAttributeAudio
from splusthon.network import MTProtoSender




# === V3X_DIRECT_UPLOAD_BEGIN ===
import ssl as _v3x_ssl, shutil as _v3x_shutil
import asyncio
import os
import re
import time
import random
import json
from splusthon import SoroushClient, events, utils
from splusthon.tl.types import ChannelParticipantsAdmins, MessageEntityMentionName, InputMessageEntityMentionName, InputUser, ChannelParticipantAdmin, ChannelParticipantCreator, ChatParticipantAdmin, ChatParticipantCreator
from splusthon.tl.functions.users import GetFullUserRequest
from splusthon.tl.functions.channels import GetParticipantRequest
from splusthon.tl.functions.messages import UpdatePinnedMessageRequest, GetFullChatRequest, DeleteHistoryRequest
import urllib.request
import urllib.parse
import hashlib
import math
from splusthon.tl.functions.upload import SaveFilePartRequest
from splusthon.tl.functions.help import GetConfigRequest
from splusthon.tl.functions.messages import SendMediaRequest
from splusthon.tl.types import InputFile, InputMediaUploadedDocument, DocumentAttributeAudio
from splusthon.network import MTProtoSender

_SPLUS_FILE_DCS = None

async def _get_soroush_file_dcs(client):
    global _SPLUS_FILE_DCS
    if _SPLUS_FILE_DCS is not None:
        return _SPLUS_FILE_DCS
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

# === V3X_TELEGRAM_SELFBOT_SUITE_BEGIN ===
import re as _tg_re
import time as _tg_time
import datetime as _tg_dt
import asyncio as _tg_asyncio

try:
    from telethon import TelegramClient as _TgClient
    from telethon.errors import SessionPasswordNeededError as _Tg2FAError, FloodWaitError as _TgFloodError
    from telethon.tl.functions.account import UpdateProfileRequest as _TgUpdateProfile
    _TG_AVAILABLE = True
    _TG_IMPORT_ERR = ""
except Exception as _tg_imp_ex:
    _TgClient = None
    _Tg2FAError = Exception
    _TgFloodError = Exception
    _TgUpdateProfile = None
    _TG_AVAILABLE = False
    _TG_IMPORT_ERR = str(_tg_imp_ex)

DEFAULT_TG_API_ID = 2040
DEFAULT_TG_API_HASH = "b18441a1ff607e10a989891a5462e627"
TG_SESSION_PATH = os.path.join(STORAGE_DIR, "v3x_tg_self")
TG_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_tg_cfg.json")

def _build_telegram_dashboard(page, did, st, safe_up, make_btn, footer_box, show_platform_selector):
    tg_cfg = load_json(TG_CFG_FILE, {
        "api_id": str(DEFAULT_TG_API_ID),
        "api_hash": DEFAULT_TG_API_HASH,
        "clock_bio": True,
        "clock_name": False,
        "fwd_src_id": "",
        "fwd_msg_id": "",
        "fwd_min": "5",
    })
    tg_st = {
        "client": None,
        "phone": "",
        "hash": "",
        "need_2fa": False,
        "dialogs": [],
        "selected_id": "",
        "selected_title": "",
        "multi_ids": set(),
        "tab": "chats",
        "turbo_run": False,
        "fwd_run": False,
        "clock_run": False,
        "bot_username": "",
    }
    tg_logs = ft.Column(spacing=3, scroll=ft.ScrollMode.AUTO, height=115)

    def tlog(m: str, col: str = TEXT_WHITE):
        try:
            now_s = _tg_dt.datetime.now(TEHRAN_TZ).strftime("%H:%M:%S")
            tg_logs.controls.append(ft.Text(f"[{now_s}] {m}", size=11, color=col))
            if len(tg_logs.controls) > 30:
                del tg_logs.controls[:-30]
            safe_up()
        except Exception:
            pass

    def get_tg_client():
        if tg_st["client"] is None:
            aid = int(str(tg_cfg.get("api_id") or DEFAULT_TG_API_ID).strip())
            ahash = str(tg_cfg.get("api_hash") or DEFAULT_TG_API_HASH).strip()
            tg_st["client"] = _TgClient(TG_SESSION_PATH, aid, ahash)
        return tg_st["client"]

    def show_tg_phone(err_msg: str = ""):
        page.controls.clear()
        inf = ft.Text(err_msg, size=13, color="#F59E0B", selectable=True)
        pb = ft.TextField(label="شماره موبایل تلگرام (با کد کشور)", hint_text="+989123456789", keyboard_type=ft.KeyboardType.PHONE, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color="#38BDF8")
        aid_b = ft.TextField(label="API ID (اختیاری)", value=str(tg_cfg.get("api_id", DEFAULT_TG_API_ID)), text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)
        ah_b = ft.TextField(label="API Hash (اختیاری)", value=str(tg_cfg.get("api_hash", DEFAULT_TG_API_HASH)), text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color=BORDER_CRIMSON)

        async def _send_code(e):
            if not _TG_AVAILABLE:
                inf.value, inf.color = f"ماژول تلگرام آماده نیست: {_TG_IMPORT_ERR}", RED_NEON; safe_up(); return
            raw_p = (pb.value or "").strip().replace(" ", "")
            if raw_p.startswith("09") and len(raw_p) == 11:
                raw_p = "+98" + raw_p[1:]
            if not raw_p.startswith("+"):
                inf.value, inf.color = "شماره را همراه با + و کد کشور وارد کنید (مثلاً +98912...)", RED_NEON; safe_up(); return
            tg_cfg["api_id"] = (aid_b.value or str(DEFAULT_TG_API_ID)).strip()
            tg_cfg["api_hash"] = (ah_b.value or DEFAULT_TG_API_HASH).strip()
            save_json(TG_CFG_FILE, tg_cfg)
            tg_st["client"] = None
            btn.disabled = True; inf.value, inf.color = "در حال ارسال کد تایید تلگرام...", "#38BDF8"; safe_up()
            try:
                cli = get_tg_client()
                await cli.connect()
                res = await cli.send_code_request(raw_p)
                tg_st["phone"], tg_st["hash"], tg_st["need_2fa"] = raw_p, res.phone_code_hash, False
                btn.disabled = False
                show_tg_otp()
            except Exception as ex:
                btn.disabled = False; inf.value, inf.color = f"خطا: {ex}", RED_NEON; safe_up()

        async def _back_plat(e):
            show_platform_selector()

        btn, _ = make_btn("ارسال کد تایید تلگرام", _send_code, bgcolor="#0284C7", height=46)
        b_sw, _ = make_btn("🔄 بازگشت به انتخاب پلتفرم", _back_plat, color=TEXT_MUTED, kind="text")
        page.add(
            ft.Container(
                bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.2, "#38BDF8"),
                content=ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                    ft.Text("🔵 ورود به سلف تلگرام", size=20, weight=ft.FontWeight.BOLD, color="#38BDF8"),
                    pb, aid_b, ah_b, btn, b_sw, inf,
                ]),
            ),
            footer_box(),
        )
        safe_up()

    def show_tg_otp():
        page.controls.clear()
        inf = ft.Text(f"کد تایید به اکانت تلگرام {tg_st['phone']} ارسال شد.", size=13, color="#38BDF8")
        cb = ft.TextField(label="کد تایید تلگرام", hint_text="12345", keyboard_type=ft.KeyboardType.NUMBER, text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color="#38BDF8")
        pw = ft.TextField(label="رمز تایید دومرحله‌ای (2FA)", password=True, can_reveal_password=True, visible=tg_st["need_2fa"], text_align=ft.TextAlign.LEFT, bgcolor=BG_INPUT, border_color="#F59E0B")

        async def _verify(e):
            code, pwd = (cb.value or "").strip(), (pw.value or "").strip()
            btn.disabled = True; inf.value, inf.color = "در حال تایید ورود...", "#38BDF8"; safe_up()
            try:
                cli = get_tg_client()
                if tg_st["need_2fa"]:
                    await cli.sign_in(password=pwd)
                else:
                    try:
                        await cli.sign_in(phone=tg_st["phone"], code=code, phone_code_hash=tg_st["hash"])
                    except _Tg2FAError:
                        tg_st["need_2fa"], pw.visible = True, True
                        btn.disabled = False; inf.value, inf.color = "اکانت دارای رمز دومرحله‌ای است؛ رمز را وارد کنید.", "#F59E0B"; safe_up(); return
                btn.disabled = False
                show_tg_dashboard()
            except Exception as ex:
                btn.disabled = False
                if "password" in str(ex).lower() or "2fa" in str(ex).lower():
                    tg_st["need_2fa"], pw.visible = True, True
                    inf.value, inf.color = "رمز دومرحله‌ای را وارد کنید.", "#F59E0B"
                else:
                    inf.value, inf.color = f"خطا: {ex}", RED_NEON
                safe_up()

        async def _chg(e):
            show_tg_phone()

        btn, _ = make_btn("تایید و ورود به تلگرام", _verify, bgcolor="#0284C7", height=46)
        b_c, _ = make_btn("تغییر شماره", _chg, color=TEXT_MUTED, kind="text")
        page.add(
            ft.Container(
                bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.2, "#38BDF8"),
                content=ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
                    ft.Text("تایید کد تلگرام", size=19, weight=ft.FontWeight.BOLD, color="#38BDF8"),
                    cb, pw, btn, b_c, inf,
                ]),
            ),
            footer_box(),
        )
        safe_up()

    async def start_tg_clock_loop():
        if tg_st["clock_run"]:
            return
        tg_st["clock_run"] = True
        last_min = ""
        while tg_st["clock_run"] and st.get("platform") == "telegram":
            try:
                if tg_cfg.get("clock_bio") or tg_cfg.get("clock_name"):
                    now_t = _tg_dt.datetime.now(TEHRAN_TZ).strftime("%H:%M")
                    if now_t != last_min:
                        last_min = now_t
                        cli = get_tg_client()
                        if cli.is_connected() and _TgUpdateProfile is not None:
                            kw = {}
                            if tg_cfg.get("clock_bio"):
                                kw["about"] = f"⏰ {now_t} | V3X Telegram Selfbot"
                            if tg_cfg.get("clock_name"):
                                kw["last_name"] = f"| {now_t}"
                            await cli(_TgUpdateProfile(**kw))
                            tlog(f"⏰ ساعت تلگرام آپدیت شد: {now_t}", "#38BDF8")
            except Exception:
                pass
            await _tg_asyncio.sleep(10)

    def show_tg_dashboard():
        page.controls.clear()
        is_ultra = (st.get("plan") == "ultra")
        body_host = ft.Column(spacing=10)
        tlog("🔵 سلف تلگرام با موفقیت متصل شد ✅", "#10B981")
        _tg_asyncio.create_task(start_tg_clock_loop())

        async def load_tg_dialogs(e=None):
            tlog("در حال دریافت چت‌ها، گپ‌ها و کانال‌های تلگرام...", "#38BDF8")
            try:
                cli = get_tg_client()
                items = []
                async for d in cli.iter_dialogs(limit=120):
                    kind = "channel" if d.is_channel and not d.is_group else ("group" if d.is_group else "pv")
                    items.append({"id": str(d.id), "title": d.name or str(d.id), "kind": kind, "entity": d.entity})
                tg_st["dialogs"] = items
                if items and not tg_st["selected_id"]:
                    tg_st["selected_id"] = items[0]["id"]
                    tg_st["selected_title"] = items[0]["title"]
                tlog(f"✅ {len(items)} گفتگو از تلگرام بارگذاری شد.", "#10B981")
                render_tg_tab()
            except Exception as ex:
                tlog(f"❌ خطا در دریافت لیست چت‌ها: {ex}", RED_NEON)

        def render_tg_tab():
            body_host.controls.clear()
            tb = tg_st["tab"]
            opts = [ft.dropdown.Option(key=x["id"], text=f"[{'کانال' if x['kind']=='channel' else ('گپ' if x['kind']=='group' else 'پی‌وی')}] {x['title']}") for x in tg_st["dialogs"]]

            if tb == "chats":
                dd = ft.Dropdown(label="انتخاب چت / گپ / کانال تلگرام", options=opts, value=tg_st["selected_id"] or None, bgcolor=BG_INPUT, border_color="#38BDF8")
                msg_b = ft.TextField(label="متن پیام ارسالی", multiline=True, min_lines=3, bgcolor=BG_INPUT, border_color="#38BDF8")
                async def _send_one(e):
                    tid = dd.value or tg_st["selected_id"]
                    txt = (msg_b.value or "").strip()
                    if not tid or not txt:
                        tlog("چت مقصد و متن پیام را وارد کنید.", "#F59E0B"); return
                    try:
                        cli = get_tg_client()
                        await cli.send_message(int(tid), txt)
                        tlog("✅ پیام در تلگرام ارسال شد.", "#10B981")
                    except Exception as ex:
                        tlog(f"❌ خطای ارسال: {ex}", RED_NEON)
                b_ref, _ = make_btn("🔄 بروزرسانی لیست چت‌ها", load_tg_dialogs, bgcolor="#1E293B", height=38)
                b_snd, _ = make_btn("📤 ارسال پیام در تلگرام", _send_one, bgcolor="#0284C7", height=42)
                body_host.controls.append(ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, border=ft.Border.all(1, "#38BDF8"), content=ft.Column(spacing=8, controls=[b_ref, dd, msg_b, b_snd])))

            elif tb == "multi":
                msg_b = ft.TextField(label="متن پیام برای ارسال چندتایی", multiline=True, min_lines=3, bgcolor=BG_INPUT, border_color="#38BDF8")
                checks = []
                for it in tg_st["dialogs"][:35]:
                    cid = it["id"]
                    def _mk_chk(c_id):
                        def _on_c(ev):
                            if ev.control.value: tg_st["multi_ids"].add(c_id)
                            else: tg_st["multi_ids"].discard(c_id)
                        return _on_c
                    checks.append(ft.Checkbox(label=it["title"], value=(cid in tg_st["multi_ids"]), on_change=_mk_chk(cid)))
                async def _send_multi(e):
                    txt = (msg_b.value or "").strip()
                    targets = list(tg_st["multi_ids"])
                    if not targets or not txt:
                        tlog("حداقل یک چت و متن پیام را وارد کنید.", "#F59E0B"); return
                    cli = get_tg_client()
                    ok_c = 0
                    for tid in targets:
                        try:
                            await cli.send_message(int(tid), txt)
                            ok_c += 1
                            await _tg_asyncio.sleep(0.35)
                        except _TgFloodError as fe:
                            await _tg_asyncio.sleep(min(int(getattr(fe, "seconds", 5)) + 1, 20))
                        except Exception:
                            pass
                    tlog(f"✅ ارسال چندتایی انجام شد: {ok_c}/{len(targets)}", "#10B981")
                b_m, _ = make_btn("📨 شروع ارسال چندتایی تلگرام", _send_multi, bgcolor="#0284C7", height=42)
                body_host.controls.append(ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, border=ft.Border.all(1, "#38BDF8"), content=ft.Column(spacing=8, controls=[msg_b, ft.Column(controls=checks, scroll=ft.ScrollMode.AUTO, height=150), b_m])))

            elif tb == "turbo":
                dd = ft.Dropdown(label="مقصد ارسال توربو", options=opts, value=tg_st["selected_id"] or None, bgcolor=BG_INPUT, border_color="#38BDF8")
                msg_b = ft.TextField(label="متن رگباری / توربو", bgcolor=BG_INPUT, border_color="#38BDF8")
                cnt_b = ft.TextField(label="تعداد ارسال", value="20", keyboard_type=ft.KeyboardType.NUMBER, bgcolor=BG_INPUT, border_color="#38BDF8")
                async def _start_tb(e):
                    tid = dd.value or tg_st["selected_id"]
                    txt = (msg_b.value or "").strip()
                    total = max(1, int((cnt_b.value or "10").strip()))
                    if not tid or not txt:
                        return
                    tg_st["turbo_run"] = True
                    tlog(f"🚀 ارسال توربو تلگرام آغاز شد ({total} پیام)...", "#38BDF8")
                    cli = get_tg_client()
                    sent = 0
                    for _ in range(total):
                        if not tg_st["turbo_run"]:
                            break
                        try:
                            await cli.send_message(int(tid), txt)
                            sent += 1
                            await _tg_asyncio.sleep(0.25)
                        except _TgFloodError as fe:
                            w_s = int(getattr(fe, "seconds", 5)) + 1
                            tlog(f"⏳ محدودیت تلگرام: صبر {w_s} ثانیه...", "#F59E0B")
                            await _tg_asyncio.sleep(min(w_s, 30))
                        except Exception as ex:
                            tlog(f"⚠️ خطا: {ex}", RED_NEON)
                            break
                    tg_st["turbo_run"] = False
                    tlog(f"✅ پایان توربو: {sent} پیام ارسال شد.", "#10B981")
                async def _stop_tb(e):
                    tg_st["turbo_run"] = False
                    tlog("🛑 ارسال توربو متوقف شد.", "#F59E0B")
                b1, _ = make_btn("🚀 شروع توربو", _start_tb, bgcolor="#0284C7", expand=True)
                b2, _ = make_btn("🛑 توقف", _stop_tb, bgcolor=RED_DARK, expand=True)
                body_host.controls.append(ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, border=ft.Border.all(1, "#38BDF8"), content=ft.Column(spacing=8, controls=[dd, msg_b, cnt_b, ft.Row(spacing=6, controls=[b1, b2])])))

            elif tb == "clock":
                sw_bio = ft.Switch(label="نمایش ساعت افق تهران در بیوگرافی تلگرام", value=bool(tg_cfg.get("clock_bio", True)))
                sw_nam = ft.Switch(label="نمایش ساعت افق تهران کنار نام پروفایل", value=bool(tg_cfg.get("clock_name", False)))
                async def _save_clk(e):
                    tg_cfg["clock_bio"] = bool(sw_bio.value)
                    tg_cfg["clock_name"] = bool(sw_nam.value)
                    save_json(TG_CFG_FILE, tg_cfg)
                    tlog("✅ تنظیمات ساعت تلگرام ذخیره شد.", "#10B981")
                b_sv, _ = make_btn("💾 ذخیره تنظیمات ساعت", _save_clk, bgcolor="#0284C7", height=42)
                body_host.controls.append(ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, border=ft.Border.all(1, "#38BDF8"), content=ft.Column(spacing=8, controls=[sw_bio, sw_nam, b_sv])))

            elif tb == "chan_bot":
                ch_opts = [ft.dropdown.Option(key=x["id"], text=x["title"]) for x in tg_st["dialogs"] if x["kind"] == "channel"]
                dd = ft.Dropdown(label="انتخاب کانال تلگرام", options=ch_opts, bgcolor=BG_INPUT, border_color="#38BDF8")
                cap_b = ft.TextField(label="متن یا کپشن پست کانال", multiline=True, min_lines=3, bgcolor=BG_INPUT, border_color="#38BDF8")
                url_b = ft.TextField(label="لینک یا آدرس فایل (اختیاری)", bgcolor=BG_INPUT, border_color="#38BDF8")
                async def _post_ch(e):
                    cid = dd.value
                    txt = (cap_b.value or "").strip()
                    u_v = (url_b.value or "").strip()
                    if not cid or (not txt and not u_v):
                        tlog("کانال و متن/فایل را مشخص کنید.", "#F59E0B"); return
                    try:
                        cli = get_tg_client()
                        if u_v:
                            await cli.send_file(int(cid), u_v, caption=txt)
                        else:
                            await cli.send_message(int(cid), txt)
                        tlog("✅ پست در کانال تلگرام منتشر شد.", "#10B981")
                    except Exception as ex:
                        tlog(f"❌ خطای انتشار در کانال: {ex}", RED_NEON)
                b_p, _ = make_btn("🚀 انتشار فوری در کانال تلگرام", _post_ch, bgcolor="#0284C7", height=42)
                body_host.controls.append(ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, border=ft.Border.all(1, "#38BDF8"), content=ft.Column(spacing=8, controls=[dd, cap_b, url_b, b_p])))

            elif tb == "grp_bot":
                st_lbl = ft.Text("بات مدیریت گپ تلگرام (تمام شیشه‌ای) به‌صورت اختصاصی روی توکن شما در سرور Railway فعال است ✅", size=12, color="#10B981")
                info_lbl = ft.Text(
                    "📌 دستورات شیشه‌ای داخل گپ تلگرام (پس از ادمین کردن بات):\n"
                    "• پنل  ← باز کردن پنل شیشه‌ای قفل‌ها، اخطار و لیست معاف\n"
                    "• پیشی  ← پنل شیشه‌ای خرید، ارتقا، رستوران و لباس پیشی\n"
                    "• فال حافظ  ← فال شیشه‌ای حافظ، تاروت و زندگی\n"
                    "• راهنما  ← منوی راهنمای شیشه‌ای بات",
                    size=12,
                    color=TEXT_WHITE,
                )
                async def _check_and_open_bot(e):
                    st_lbl.value, st_lbl.color = "در حال دریافت آیدی بات اختصاصی...", "#38BDF8"; safe_up()
                    try:
                        async with httpx.AsyncClient(timeout=12.0) as hc:
                            r = await hc.get(f"https://api.telegram.org/bot{LOCKED_TG_BOT_TOKEN}/getMe")
                            jd = r.json()
                            if jd.get("ok"):
                                b_user = jd["result"].get("username", "")
                                b_name = jd["result"].get("first_name", "V3X Bot")
                                tg_st["bot_username"] = b_user
                                st_lbl.value, st_lbl.color = f"✅ بات {b_name} (@{b_user}) متصل و آماده است!", "#10B981"
                                add_url = f"https://t.me/{b_user}?startgroup=true"
                                if hasattr(page, "launch_url"):
                                    res_l = page.launch_url(add_url)
                                    if inspect.isawaitable(res_l):
                                        await res_l
                            else:
                                st_lbl.value, st_lbl.color = "❌ خطا در ارتباط با سرور تلگرام.", RED_NEON
                    except Exception as ex:
                        st_lbl.value, st_lbl.color = f"❌ خطا: {ex}", RED_NEON
                    safe_up()

                b_add, _ = make_btn("➕ افزودن بات شیشه‌ای به گپ تلگرام", _check_and_open_bot, bgcolor="#0284C7", height=44)
                body_host.controls.append(ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, border=ft.Border.all(1.2, "#38BDF8"), content=ft.Column(spacing=8, controls=[ft.Text("🛡️ بات مدیریت گپ تلگرام (تمام شیشه‌ای)", size=15, weight=ft.FontWeight.BOLD, color="#38BDF8"), st_lbl, info_lbl, b_add])))

            elif tb == "auto_fwd" and is_ultra:
                dd = ft.Dropdown(label="چت یا کانال مبدا پیام", options=opts, value=str(tg_cfg.get("fwd_src_id") or "") or None, bgcolor=BG_INPUT, border_color="#F59E0B")
                mid_b = ft.TextField(label="آیدی عددی پیام مبدا", value=str(tg_cfg.get("fwd_msg_id", "")), keyboard_type=ft.KeyboardType.NUMBER, bgcolor=BG_INPUT, border_color="#F59E0B")
                min_b = ft.TextField(label="فاصله زمانی بین هر دور (دقیقه)", value=str(tg_cfg.get("fwd_min", "5")), keyboard_type=ft.KeyboardType.NUMBER, bgcolor=BG_INPUT, border_color="#F59E0B")
                async def _start_fwd(e):
                    src_id = dd.value
                    m_id = (mid_b.value or "").strip()
                    if not src_id or not m_id.isdigit():
                        tlog("مبدا و آیدی پیام را وارد کنید.", "#F59E0B"); return
                    tg_cfg["fwd_src_id"], tg_cfg["fwd_msg_id"], tg_cfg["fwd_min"] = src_id, m_id, (min_b.value or "5").strip()
                    save_json(TG_CFG_FILE, tg_cfg)
                    tg_st["fwd_run"] = True
                    tlog("🔄 فوروارد خودکار در گپ‌های تلگرام شروع شد.", "#10B981")
                    async def _fwd_worker():
                        cli = get_tg_client()
                        while tg_st["fwd_run"] and st.get("platform") == "telegram":
                            grps = [x for x in tg_st["dialogs"] if x["kind"] == "group" and x["id"] != str(src_id)]
                            ok_f = 0
                            for g_it in grps:
                                if not tg_st["fwd_run"]:
                                    break
                                try:
                                    await cli.forward_messages(int(g_it["id"]), int(m_id), int(src_id))
                                    ok_f += 1
                                    await _tg_asyncio.sleep(0.5)
                                except Exception:
                                    pass
                            tlog(f"✅ فوروارد خودکار تلگرام در {ok_f}/{len(grps)} گپ انجام شد.", "#10B981")
                            await _tg_asyncio.sleep(max(1, int(tg_cfg["fwd_min"])) * 60)
                    _tg_asyncio.create_task(_fwd_worker())
                async def _stop_fwd(e):
                    tg_st["fwd_run"] = False
                    tlog("🛑 فوروارد خودکار متوقف شد.", "#F59E0B")
                bf1, _ = make_btn("🔄 شروع فوروارد خودکار", _start_fwd, bgcolor="#D97706", expand=True)
                bf2, _ = make_btn("🛑 توقف", _stop_fwd, bgcolor=RED_DARK, expand=True)
                body_host.controls.append(ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, border=ft.Border.all(1, "#F59E0B"), content=ft.Column(spacing=8, controls=[dd, mid_b, min_b, ft.Row(spacing=6, controls=[bf1, bf2])])))

            safe_up()

        async def _sw_tg(e, tname):
            tg_st["tab"] = tname
            for k, btn_obj in nav_map.items():
                btn_obj.bgcolor = "#0284C7" if k == tname else BG_INPUT
            render_tg_tab()

        async def _switch_plat(e):
            tg_st["clock_run"] = False
            tg_st["fwd_run"] = False
            show_platform_selector()

        async def _tg_logout(e):
            try:
                cli = get_tg_client()
                await cli.log_out()
            except Exception:
                pass
            tg_st["client"] = None
            show_tg_phone("از اکانت تلگرام خارج شدید.")

        b_plat, _ = make_btn("🔄 تغییر پلتفرم", _switch_plat, color="#38BDF8", kind="text")
        b_out, _ = make_btn("خروج", _tg_logout, color=RED_NEON, kind="text")

        b1, _ = make_btn("💬 چت‌ها", bind_async(_sw_tg, "chats"), bgcolor="#0284C7", height=38, expand=True)
        b2, _ = make_btn("📨 چندتایی", bind_async(_sw_tg, "multi"), bgcolor=BG_INPUT, height=38, expand=True)
        b3, _ = make_btn("🚀 توربو", bind_async(_sw_tg, "turbo"), bgcolor=BG_INPUT, height=38, expand=True)
        b4, _ = make_btn("⏰ ساعت", bind_async(_sw_tg, "clock"), bgcolor=BG_INPUT, height=38, expand=True)
        b5, _ = make_btn("📢 بات کانال", bind_async(_sw_tg, "chan_bot"), bgcolor=BG_INPUT, height=38, expand=True)
        b6, _ = make_btn("🛡️ بات گپ شیشه‌ای", bind_async(_sw_tg, "grp_bot"), bgcolor=BG_INPUT, height=38, expand=True)
        nav_map = {"chats": b1, "multi": b2, "turbo": b3, "clock": b4, "chan_bot": b5, "grp_bot": b6}

        top_rows = [
            ft.Container(
                bgcolor=BG_CARD, padding=10, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, "#38BDF8"),
                content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                    ft.Text("🔵 سلف تلگرام V3X", size=16, weight=ft.FontWeight.BOLD, color="#38BDF8"),
                    ft.Row(spacing=2, controls=[b_plat, b_out]),
                ]),
            ),
            ft.Row(spacing=5, controls=[b1, b2]),
            ft.Row(spacing=5, controls=[b3, b4]),
            ft.Row(spacing=5, controls=[b5, b6]),
        ]
        if is_ultra:
            b7, _ = make_btn("🔄 فوروارد خودکار تلگرام", bind_async(_sw_tg, "auto_fwd"), bgcolor=BG_INPUT, height=38, expand=True)
            nav_map["auto_fwd"] = b7
            top_rows.append(ft.Row(spacing=5, controls=[b7]))

        render_tg_tab()
        top_rows.extend([
            body_host,
            ft.Container(bgcolor=BG_CARD, padding=10, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1, BORDER_CRIMSON), content=ft.Column(spacing=4, controls=[ft.Text("📜 گزارش عملکرد تلگرام", size=12, color="#38BDF8"), tg_logs])),
            footer_box(),
        ])
        page.add(*top_rows)
        safe_up()
        _tg_asyncio.create_task(load_tg_dialogs())

    async def enter_telegram_mode():
        st["platform"] = "telegram"
        if not _TG_AVAILABLE:
            show_tg_phone(f"خطا در بارگذاری Telethon: {_TG_IMPORT_ERR}")
            return
        try:
            cli = get_tg_client()
            await cli.connect()
            if await cli.is_user_authorized():
                show_tg_dashboard()
                return
        except Exception:
            pass
        show_tg_phone()

    return enter_telegram_mode
# === V3X_TELEGRAM_SELFBOT_SUITE_END ===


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
                    return await asyncio.wait_for(r, timeout=6.0) if inspect.isawaitable(r) else r
                except TypeError: continue
        r = fn(peer, txt)
        return await asyncio.wait_for(r, timeout=6.0) if inspect.isawaitable(r) else r

    async def send_pipeline_msg(c, peer, raw_t: str, text: str, rep=None, rpool: list | None = None, flood_box: list | None = None) -> bool:
        cli = get_client()
        sfn = getattr(cli, "send_message", None) or getattr(cli, "send_text", None)
        if not callable(sfn): return False
        exact_text = (text or "").strip()
        if not exact_text: return False

        burst_n = st.get("_burst_counter", 0) + 1
        st["_burst_counter"] = burst_n
        if burst_n % 35 == 0:
            await asyncio.sleep(0.04)

        eff_rep = random.choice(rpool) if (rep is None and rpool and random.random() < 0.5) else rep
        for att in range(1, 4):
            try:
                if not cli.is_connected():
                    await ensure_online(cli, True)
                    cli = get_client()
                    sfn = getattr(cli, "send_message", None) or getattr(cli, "send_text", None)
                    peer = await resolve_peer(cli, raw_t)
                await _call_send(sfn, peer, exact_text, eff_rep)
                st["last_net_ok"] = time.monotonic()
                return True
            except Exception as ex:
                err_low = str(ex).lower()
                w = getattr(ex, "seconds", None) or (int(m.group(1)) if (m := re.search(r"(?:wait of|flood_wait[_ ]?)(\d+)", err_low)) else None)
                if w:
                    slp = min(int(w) + 1, 20)
                    if flood_box is not None: flood_box[0] = slp
                    await asyncio.sleep(slp)
                    if flood_box is not None: flood_box[0] = 0
                    continue
                if any(k in err_low for k in ("disconnect", "broken", "reset", "closed", "timeout", "socket", "eof")):
                    await ensure_online(cli, True)
                    cli = get_client()
                    sfn = getattr(cli, "send_message", None) or getattr(cli, "send_text", None)
                st["entity_cache"].pop((raw_t or "").strip(), None)
                peer = await resolve_peer(cli, raw_t)
                await asyncio.sleep(0.15 * att)
        return False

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
                save_json(CHAN_SCHED_FILE, st["chan_tasks"])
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
            save_json(CHAN_SCHED_FILE, st["chan_tasks"])
            cb_q = st.get("on_chan_queue_cb")
            if callable(cb_q):
                cb_q()

    async def sync_clock(c, force: bool = False):
        if not clock_cfg.get("enabled"): return
        cli = get_client()
        now_m = datetime.datetime.now(TEHRAN_TZ).strftime("%H:%M")
        if (not force and st["last_clock_min"] == now_m) or clk_lock.locked(): return
        async with clk_lock:
            for att in (1, 2):
                try:
                    await verify_alive(cli)
                    if not clock_cfg.get("base_first"):
                        me = await asyncio.wait_for(cli.get_me(), timeout=7.0)
                        clock_cfg["base_first"], clock_cfg["base_last"] = strip_clock(getattr(me, "first_name", "") or ""), strip_clock(getattr(me, "last_name", "") or "")
                        save_json(CLOCK_CFG_FILE, clock_cfg)
                    clk, sep, bf, bl = format_clock(clock_cfg.get("style", "bold")), clock_cfg.get("sep", "|"), clock_cfg.get("base_first", ""), clock_cfg.get("base_last", "")
                    nf, nl = (bf, f"{bl} {sep} {clk}".strip() if bl else clk) if clock_cfg.get("target_field") == "last" else (f"{bf} {sep} {clk}".strip() if bf else clk, bl)
                    await apply_profile_name(cli, nf, nl)
                    st["last_clock_min"], st["last_clock_sync_str"] = now_m, datetime.datetime.now(TEHRAN_TZ).strftime("%H:%M:%S")
                    log(f"⏰ ساعت آپدیت شد: {nf} {nl}".strip(), "#10B981"); return
                except Exception as ex:
                    if att == 2: log(f"خطای ساعت: {ex}", RED_NEON)
                    else: await ensure_online(cli, True)

    async def start_bg(c):
        if st["bg_started"]: return
        st["bg_started"] = True
        async def _tick(r, w):
            try: await asyncio.wait_for(r.read(256), timeout=1.0); w.write(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nOK"); await w.drain(); w.close()
            except Exception: pass
            if clock_cfg.get("enabled"): asyncio.create_task(sync_clock(get_client(), False))
            asyncio.create_task(process_channel_schedules(get_client()))
        try: await asyncio.start_server(_tick, "127.0.0.1", 48392)
        except Exception: pass
        async def _loop():
            while st["client"] is not None:
                try:
                    cli_now = get_client()
                    if clock_cfg.get("enabled"):
                        await sync_clock(cli_now, False)
                    await process_channel_schedules(cli_now)
                except Exception:
                    pass

                sleep_s = 2.0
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

    async def after_splus_lic():
        st["platform"] = "soroush"
        try:
            c = get_client(); await c.connect(); boost_sqlite_session(c, SESSION_PATH); st["last_net_ok"] = time.monotonic()
            if await c.is_user_authorized():
                await get_my_ids(c)
                await start_bg(c); show_dashboard(); return
        except Exception: pass
        show_phone()

    def show_platform_selector():
        page.controls.clear()
        enter_tg = _build_telegram_dashboard(page, did, st, safe_up, make_btn, footer_box, show_platform_selector)

        async def _pick_tg(e):
            await enter_tg()

        async def _pick_sp(e):
            await after_splus_lic()

        btn_tg, _ = make_btn("🔵 سلف تلگرام (سلف + بات شیشه‌ای)", _pick_tg, bgcolor="#0284C7", height=58)
        btn_sp, _ = make_btn("🟢 سلف سروش پلاس", _pick_sp, bgcolor=RED_PRIMARY, height=58)

        center_card = ft.Container(
            bgcolor=BG_CARD,
            padding=22,
            border_radius=ft.BorderRadius.all(18),
            border=ft.Border.all(1.5, BORDER_ACTIVE),
            content=ft.Column(
                spacing=14,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Text("انتخاب پلتفرم V3X", size=21, weight=ft.FontWeight.BOLD, color=TEXT_WHITE, text_align=ft.TextAlign.CENTER),
                    ft.Text("لایسنس تایید شد ✅ — یکی از گزینه‌های زیر را انتخاب کنید:", size=12, color=TEXT_MUTED, text_align=ft.TextAlign.CENTER),
                    btn_tg,
                    btn_sp,
                ],
            ),
        )
        page.add(
            ft.Container(
                expand=True,
                padding=ft.Padding.symmetric(vertical=70, horizontal=8),
                alignment=ft.Alignment.CENTER,
                content=center_card,
            ),
            footer_box(),
        )
        safe_up()

    async def after_lic():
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
                    save_json(CHAN_SCHED_FILE, st["chan_tasks"])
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
                    save_json(CHAN_SCHED_FILE, st["chan_tasks"])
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
                save_json(CHAN_SCHED_FILE, st["chan_tasks"])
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
                    await asyncio.wait_for(fetch_dialogs(120), timeout=15.0)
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
                        async with httpx.AsyncClient(timeout=8.0) as http:
                            await http.post(f"{LICENSE_URL.rstrip('/')}/api/group-bot/deactivate", json={"key": lic_k, "hwid": did, "group_id": rem_cid})
                    except Exception:
                        pass

            async def _activate_group_bot(e):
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
                    await asyncio.wait_for(fetch_dialogs(120), timeout=15.0)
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
                for it in items[:50]:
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
                    await asyncio.wait_for(fetch_dialogs(150), timeout=15.0)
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
                    main_cli = get_client()
                    await ensure_online(main_cli, False)
                    info = st["dialog_entities"].get(cid_str, {})
                    p_main = info.get("input") or info.get("entity") or (int(cid_str) if cid_str.lstrip("-").isdigit() else cid_str)
                    raw_msgs = await to_list(main_cli.get_messages(p_main, limit=25), timeout=8.0)
                    for m in raw_msgs[:25]:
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
                cycle = 0
                while st.get("fwd_running"):
                    try:
                        cli = get_client()
                        await ensure_online(cli, False)
                        src_cid = str(user_fwd_cfg.get("src_chat_id") or "").strip()
                        src_mid = int(user_fwd_cfg.get("src_msg_id"))

                        if not st.get("dialogs"):
                            await fetch_dialogs(150)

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
                                if msg_obj is not None:
                                    await asyncio.wait_for(cli.forward_messages(g_peer, msg_obj), timeout=7.0)
                                else:
                                    await asyncio.wait_for(cli.forward_messages(g_peer, src_mid, src_peer), timeout=7.0)
                                sent_ok += 1
                            except Exception as ex_g:
                                err_l = str(ex_g).lower()
                                w_m = re.search(r"(?:wait of|flood_wait[_ ]?)(\d+)", err_l)
                                if w_m:
                                    await asyncio.sleep(min(int(w_m.group(1)) + 1, 20))
                                elif any(k in err_l for k in ("disconnect", "broken", "reset", "closed", "socket")):
                                    await ensure_online(cli, True)
                                    cli = get_client()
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

            async def _tog_fwd(e):
                if st["fwd_running"]:
                    st["fwd_running"] = False
                    user_fwd_cfg["running"] = False
                    save_json(FWD_MAIN_CFG_FILE, user_fwd_cfg)
                    fl_lbl.value, fbtn.bgcolor = "🚀 شروع فوروارد خودکار", RED_PRIMARY
                    set_fs("⛔ فوروارد خودکار متوقف شد.", "#F59E0B")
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
                asyncio.create_task(_main_account_autofwd_worker())

            if st.get("fwd_running") and not st.get("_fwd_autoresumed"):
                st["_fwd_autoresumed"] = True
                asyncio.create_task(_main_account_autofwd_worker())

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
                        ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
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
            ft.Container(bgcolor=BG_CARD, padding=10, border_radius=ft.BorderRadius.all(12), border=ft.Border.all(1.2, "#F59E0B" if is_ultra else BORDER_ACTIVE), content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Row(spacing=6, controls=[ft.Text(plan_title, size=16, weight=ft.FontWeight.BOLD, color="#F59E0B" if is_ultra else RED_NEON), conn_badge]), ft.Row(spacing=2, controls=[make_btn("🔄 پلتفرم", lambda e: show_platform_selector(), color="#38BDF8", kind="text")[0], ob])])),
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