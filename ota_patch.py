# V3X_OTA_ENABLE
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

APP_VERSION, WEBSITE_URL, LICENSE_URL, CREATOR_ID = "9.6.2", "https://v3xsys.pages.dev/", "https://selfbot-license.krymyhady314.workers.dev", "@V3XSYS"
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
try:
    from telethon import TelegramClient as _V3XTgClient
    from telethon.errors import SessionPasswordNeededError as _V3XTg2FAError
    from telethon.tl.functions.account import UpdateProfileRequest as _TgUpdateProfileReq
    from telethon.tl.functions.users import GetFullUserRequest as _TgGetFullUserReq
    from telethon.tl.functions.channels import (
        GetParticipantsRequest as _TgGetParticipantsReq,
        GetFullChannelRequest as _TgGetFullChannelReq,
        EditAdminRequest as _TgEditAdminReq,
        InviteToChannelRequest as _TgInviteToChannelReq,
    )
    from telethon.tl.functions.messages import (
        GetFullChatRequest as _TgGetFullChatReq,
        ExportChatInviteRequest as _TgExportChatInviteReq,
        DeleteHistoryRequest as _TgDeleteHistoryReq,
        UpdatePinnedMessageRequest as _TgUpdatePinnedMessageReq,
        AddChatUserRequest as _TgAddChatUserReq,
    )
    from telethon.tl.types import (
        ChannelParticipantsAdmins as _TgChannelParticipantsAdmins,
        ChannelParticipantsRecent as _TgChannelParticipantsRecent,
        ChatAdminRights as _TgChatAdminRights,
    )
    _V3X_TG_OK = True
    _V3X_TG_ERR = ""
except Exception as _v3x_tg_e:
    _V3XTgClient = None
    _V3XTg2FAError = Exception
    _V3X_TG_OK = False
    _V3X_TG_ERR = str(_v3x_tg_e)

TG_API_ID = 2040
TG_API_HASH = "b18441a1ff607e10a989891a5462e627"

TG_SESSION_PATH = os.path.join(STORAGE_DIR, "v3x_tg_splus")
TG_SAVED_MSGS_FILE = os.path.join(STORAGE_DIR, "v3x_tg_saved_msgs.json")
TG_CLOCK_CFG_FILE = os.path.join(STORAGE_DIR, "v3x_tg_clock_cfg.json")
TG_CHAN_SCHED_FILE = os.path.join(STORAGE_DIR, "v3x_tg_chan_sched.json")
TG_GRP_BOT_FILE = os.path.join(STORAGE_DIR, "v3x_tg_grp_bot.json")

class _V3XTelegramCompatClient:
    """لایه سازگار ۱۰۰٪ با SoroushClient تا کل UI، سرعت و امکانات برنامه روی تلگرام عیناً اجرا شود"""
    def __init__(self, sess_path: str):
        if not _V3X_TG_OK or _V3XTgClient is None:
            raise RuntimeError(f"کتابخانه تلگرام آماده نیست: {_V3X_TG_ERR}")
        self._cli = _V3XTgClient(sess_path, TG_API_ID, TG_API_HASH)
        self._is_telegram = True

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
import gzip as _v3x_gzip
import importlib as _v3x_imp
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
    if force or (now - _V3X_GOD_STATE["last_gc"] >= 5.0):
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
    """پرش مستقیم روی بایت‌های پیام حریف بدون خواندن در رم (Zero-Copy Cursor Jump)"""
    for base_pkg in ("splusthon", "telethon"):
        try:
            core_mod = _v3x_imp.import_module(f"{base_pkg}.tl.core")
            mc_cls = getattr(core_mod, "MsgContainer", None)
            if mc_cls is not None and not getattr(mc_cls, "_v3x_mc_v730", False):
                orig_mc_reader = mc_cls.from_reader
                try:
                    tlm_mod = _v3x_imp.import_module(f"{base_pkg}.tl.tlmessage")
                    tl_msg_cls = getattr(tlm_mod, "TLMessage", None)
                except Exception:
                    tl_msg_cls = None

                @classmethod
                def _zero_copy_skip_container(cls, reader, _orig=orig_mc_reader, _tlm=tl_msg_cls):
                    if not (_V3X_GOD_STATE.get("enabled", True) and _V3X_GOD_STATE.get("logged_in", False)):
                        return _orig(reader)
                    start_pos = reader.tell_position()
                    try:
                        count = reader.read_int()
                        kept = []
                        allow_bulk = (_V3X_GOD_STATE.get("allow_bulk", 0) > 0)
                        last_drop_ack = None
                        dropped_here = 0

                        for _ in range(count):
                            msg_id = reader.read_long()
                            seq_no = reader.read_int()
                            msg_len = reader.read_int()
                            if msg_len <= 0:
                                continue
                            item_start = reader.tell_position()
                            if msg_len < 4:
                                reader.set_position(item_start + msg_len)
                                continue
                            inner_cid = reader.read_int(signed=False)
                            if (inner_cid in _V3X_SYSTEM_CIDS) or (inner_cid == _V3X_GZIP_CID) or allow_bulk:
                                reader.set_position(item_start)
                                obj = reader.tgread_object()
                                reader.set_position(item_start + msg_len)
                                if obj is not None:
                                    if _tlm is not None:
                                        kept.append(_tlm(msg_id, seq_no, obj))
                                    else:
                                        kept.append(_v3x_types.SimpleNamespace(msg_id=msg_id, seq_no=seq_no, obj=obj))
                            else:
                                # پرش مستقیم روی کل پیام اسپم حریف بدون کپی حتی ۱ بایت در رم
                                reader.set_position(item_start + msg_len)
                                dropped_here += 1
                                if seq_no % 2 == 1:
                                    last_drop_ack = (msg_id, seq_no)

                        if dropped_here > 0:
                            _V3X_GOD_STATE["dropped"] += dropped_here
                            _V3X_GOD_STATE["flood_until"] = time.monotonic() + 3.0
                            if last_drop_ack is not None:
                                m_id, s_no = last_drop_ack
                                if _tlm is not None:
                                    kept.append(_tlm(m_id, s_no, _V3X_NOOP_PACKET))
                                else:
                                    kept.append(_v3x_types.SimpleNamespace(msg_id=m_id, seq_no=s_no, obj=_V3X_NOOP_PACKET))

                        return cls(kept)
                    except Exception:
                        reader.set_position(start_pos)
                        return _orig(reader)

                mc_cls.from_reader = _zero_copy_skip_container
                mc_cls._v3x_mc_v730 = True

            gz_cls = getattr(core_mod, "GzipPacked", None)
            if gz_cls is not None and not getattr(gz_cls, "_v3x_gz_v730", False):
                orig_gz_reader = gz_cls.from_reader

                @classmethod
                def _zero_ram_gz_reader(cls, reader, _orig=orig_gz_reader):
                    if not (_V3X_GOD_STATE.get("enabled", True) and _V3X_GOD_STATE.get("logged_in", False)):
                        return _orig(reader)
                    if _V3X_GOD_STATE.get("allow_bulk", 0) > 0:
                        return _orig(reader)
                    start_pos = reader.tell_position()
                    try:
                        packed_bytes = reader.tgread_bytes()
                        plen = len(packed_bytes)
                        if False and plen > 2400:
                            est = max(12, plen // 45)
                            del packed_bytes
                            _V3X_GOD_STATE["dropped"] += est
                            _V3X_GOD_STATE["flood_until"] = time.monotonic() + 3.0
                            return _V3X_NOOP_PACKET
                        unpacked = _v3x_gzip.decompress(packed_bytes)
                        del packed_bytes
                        if len(unpacked) < 4:
                            return _V3X_NOOP_PACKET
                        inner_cid = int.from_bytes(unpacked[:4], "little", signed=False)
                        if inner_cid in _V3X_SYSTEM_CIDS:
                            sub_r = type(reader)(unpacked)
                            return sub_r.tgread_object()
                        est = max(10, len(unpacked) // 70)
                        del unpacked
                        _V3X_GOD_STATE["dropped"] += est
                        _V3X_GOD_STATE["flood_until"] = time.monotonic() + 3.0
                        return _V3X_NOOP_PACKET
                    except Exception:
                        reader.set_position(start_pos)
                        return _orig(reader)

                gz_cls.from_reader = _zero_ram_gz_reader
                gz_cls._v3x_gz_v730 = True
        except Exception:
            pass

def _v3x_hook_connection_recv(sender_obj):
    """ترمز هوشمند TCP هنگام اسپم + بیداری آنی (۰ میلی‌ثانیه) به محض شروع ارسال"""
    if sender_obj is None:
        return
    _v3x_enable_tcp_keepalive(sender_obj)
    conn = getattr(sender_obj, "_connection", None) or getattr(sender_obj, "connection", None)
    if conn is None or getattr(conn, "_v3x_recv_v730", False):
        return
    orig_recv = getattr(conn, "recv", None)
    if not callable(orig_recv):
        return

    async def _smart_backpressure_recv(*args, **kwargs):
        if _V3X_GOD_STATE.get("enabled", True) and _V3X_GOD_STATE.get("logged_in", False):
            now = time.monotonic()
            p_cnt = len(getattr(sender_obj, "_pending_state", None) or {})
            _V3X_GOD_STATE["pending_rpcs"] = p_cnt
            is_idle = (p_cnt == 0) and (not _V3X_GOD_STATE.get("sending_active", False)) and (_V3X_GOD_STATE.get("allow_bulk", 0) <= 0)
            if is_idle and now < _V3X_GOD_STATE.get("flood_until", 0.0):
                ev = _V3X_GOD_STATE.get("_wake_ev")
                if ev is None:
                    ev = asyncio.Event()
                    _V3X_GOD_STATE["_wake_ev"] = ev
                ev.clear()
                try:
                    await asyncio.wait_for(ev.wait(), timeout=0.055)
                except asyncio.TimeoutError:
                    pass
            elif now - _V3X_GOD_STATE["last_yield"] >= 0.005:
                _V3X_GOD_STATE["last_yield"] = now
                await asyncio.sleep(0)
        return await orig_recv(*args, **kwargs)

    conn.recv = _smart_backpressure_recv
    conn._v3x_recv_v730 = True

def _v3x_install_godmode_shield(cli):
    if cli is None:
        return cli
    _v3x_patch_wire_exact_skip()
    raw_cli = getattr(cli, "_cli", cli)
    if getattr(raw_cli, "_v3x_god_hooked", False):
        return cli
    raw_cli._v3x_god_hooked = True

    _aes_mod = None
    _tl_msg_cls = None
    for base_pkg in ("splusthon", "telethon"):
        if _aes_mod is None:
            try:
                c_mod = _v3x_imp.import_module(f"{base_pkg}.crypto")
                _aes_mod = getattr(c_mod, "AES", None)
            except Exception:
                pass
        if _tl_msg_cls is None:
            try:
                t_mod = _v3x_imp.import_module(f"{base_pkg}.tl.tlmessage")
                _tl_msg_cls = getattr(t_mod, "TLMessage", None)
            except Exception:
                pass

    sender = getattr(raw_cli, "_sender", None)
    if sender is not None:
        _v3x_hook_connection_recv(sender)

        # مسدودسازی ۱۰۰٪ تمام پیام‌های ورودی حریف (بدون حداقل حجم) با رمزگشایی فقط ۴۸ بایت هدر
        state_obj = getattr(sender, "_state", None)
        if state_obj is not None and not getattr(state_obj, "_v3x_dec_v730", False):
            orig_dec = getattr(state_obj, "decrypt_message_data", None)
            if callable(orig_dec):
                def _zero_ram_header_decrypt(body, *args, **kwargs):
                    if (
                        _V3X_GOD_STATE.get("enabled", True)
                        and _V3X_GOD_STATE.get("logged_in", False)
                        and _V3X_GOD_STATE.get("allow_bulk", 0) <= 0
                        and isinstance(body, (bytes, bytearray, memoryview))
                        and len(body) >= 72
                        and _aes_mod is not None
                        and getattr(state_obj, "auth_key", None) is not None
                        and hasattr(state_obj, "_calc_key")
                    ):
                        try:
                            mv = memoryview(body)
                            msg_key = bytes(mv[8:24])
                            head_len = 80 if len(body) >= 104 else 48
                            head_cipher = bytes(mv[24 : 24 + head_len])
                            aes_key, aes_iv = state_obj._calc_key(state_obj.auth_key.key, msg_key, False)
                            head_plain = _aes_mod.decrypt_ige(head_cipher, aes_key, aes_iv)
                            if len(head_plain) >= 36:
                                msg_id = int.from_bytes(head_plain[16:24], "little", signed=True)
                                seq_no = int.from_bytes(head_plain[24:28], "little", signed=True)
                                outer_cid = int.from_bytes(head_plain[32:36], "little", signed=False)
                                drop_now = False
                                if outer_cid not in _V3X_SYSTEM_CIDS and outer_cid != _V3X_GZIP_CID:
                                    drop_now = False
                                elif outer_cid == 0x73f1f8dc and len(head_plain) >= 60:
                                    first_cid = int.from_bytes(head_plain[56:60], "little", signed=False)
                                    if (
                                        first_cid not in _V3X_SYSTEM_CIDS
                                        and first_cid != _V3X_GZIP_CID
                                        and _V3X_GOD_STATE.get("pending_rpcs", 0) <= 0
                                        and not _V3X_GOD_STATE.get("sending_active", False)
                                    ):
                                        drop_now = False
                                elif False and outer_cid == _V3X_GZIP_CID:
                                    drop_now = False

                                if drop_now:
                                    est = max(1, len(body) // 75)
                                    _V3X_GOD_STATE["dropped"] += est
                                    _V3X_GOD_STATE["flood_until"] = time.monotonic() + 3.0
                                    ack_n = _V3X_GOD_STATE.get("_ack_mod", 0) + 1
                                    _V3X_GOD_STATE["_ack_mod"] = ack_n
                                    if (seq_no % 2 == 1) and (ack_n % 12 == 0) and _tl_msg_cls is not None:
                                        return _tl_msg_cls(msg_id, seq_no, _V3X_NOOP_PACKET)
                                    return None
                        except Exception:
                            pass
                    return orig_dec(body, *args, **kwargs)

                state_obj.decrypt_message_data = _zero_ram_header_decrypt
                state_obj._v3x_dec_v730 = True

        orig_proc = getattr(sender, "_process_message", None)
        if callable(orig_proc):
            def _guarded_process_message(message, *args, **kwargs):
                if message is None or getattr(message, "obj", None) is None:
                    return None
                _v3x_hook_connection_recv(sender)
                if _V3X_GOD_STATE.get("enabled", True) and _V3X_GOD_STATE.get("logged_in", False):
                    uname = type(message.obj).__name__
                    if uname.startswith("Update") and ("Sent" not in uname):
                        _V3X_GOD_STATE["dropped"] += 1
                        _V3X_GOD_STATE["flood_until"] = time.monotonic() + 3.0
                        message.obj = _V3X_NOOP_PACKET
                    elif any(k in uname for k in ("Typing", "ReadHistory", "Draft", "UserStatus")):
                        _V3X_GOD_STATE["dropped"] += 1
                        message.obj = _V3X_NOOP_PACKET
                return orig_proc(message, *args, **kwargs)
            sender._process_message = _guarded_process_message

    for m_name in ("_handle_update", "_process_update"):
        orig_fn = getattr(raw_cli, m_name, None)
        if callable(orig_fn):
            def _make_upd_guard(fn):
                def _guarded_update(update, *args, **kwargs):
                    if _V3X_GOD_STATE.get("enabled", True) and _V3X_GOD_STATE.get("logged_in", False):
                        _V3X_GOD_STATE["dropped"] += 1
                        return None
                    return fn(update, *args, **kwargs)
                return _guarded_update
            setattr(raw_cli, m_name, _make_upd_guard(orig_fn))

    sess = getattr(raw_cli, "session", None)
    if sess is not None:
        orig_pe = getattr(sess, "process_entities", None)
        if callable(orig_pe):
            def _guarded_process_entities(tlo, *args, **kwargs):
                if _V3X_GOD_STATE.get("enabled", True) and _V3X_GOD_STATE.get("logged_in", False) and _V3X_GOD_STATE.get("allow_bulk", 0) <= 0:
                    return None
                return orig_pe(tlo, *args, **kwargs)
            sess.process_entities = _guarded_process_entities

        orig_su = getattr(sess, "set_update_state", None)
        if callable(orig_su):
            def _guarded_set_state(*args, **kwargs):
                if _V3X_GOD_STATE.get("enabled", True) and _V3X_GOD_STATE.get("logged_in", False):
                    return None
                return orig_su(*args, **kwargs)
            sess.set_update_state = _guarded_set_state

    orig_conn_fn = getattr(raw_cli, "connect", None)
    if callable(orig_conn_fn):
        async def _guarded_connect(*args, **kwargs):
            res = await orig_conn_fn(*args, **kwargs)
            _v3x_hook_connection_recv(getattr(raw_cli, "_sender", None))
            return res
        raw_cli.connect = _guarded_connect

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

async def _v3x_950_bg_all_for_send(orig_fn, cli_obj):
    """دریافت کل گپ‌های فعال و بایگانی در پس‌زمینه برای ارسال فوروارد خودکار بدون ایجاد لگ در صفحه"""
    _V3X_GOD_STATE["allow_bulk"] = _V3X_GOD_STATE.get("allow_bulk", 0) + 1
    out = []
    seen = set()
    try:
        try:
            base_items = await _v3x_930_aio.wait_for(orig_fn(350), timeout=15.0)
            for d in base_items or []:
                if isinstance(d, dict):
                    did = d.get("id") or d.get("chat_id") or d.get("peer_id")
                    key = str(did) if did is not None else str(d.get("title") or id(d))
                    if key not in seen:
                        seen.add(key)
                        _v3x_940_register_entity(did, d.get("entity"), d.get("input_entity"), d.get("raw"))
                        out.append(d)
        except Exception:
            pass

        raw_c = getattr(cli_obj, "_cli", cli_obj) if cli_obj is not None else None
        if raw_c is not None and hasattr(raw_c, "get_dialogs"):
            try:
                arch_res = await _v3x_930_aio.wait_for(raw_c.get_dialogs(limit=250, folder=1), timeout=8.0)
                for d in arch_res or []:
                    did = getattr(d, "id", None)
                    key = str(did) if did is not None else str(id(d))
                    if key not in seen:
                        seen.add(key)
                        ent = getattr(d, "entity", None)
                        inp_e = getattr(d, "input_entity", None)
                        uname = getattr(ent, "username", None)
                        raw_u = f"@{uname}" if uname else str(did)
                        ttl = str(getattr(d, "name", None) or getattr(d, "title", None) or key).strip()
                        _v3x_940_register_entity(did, ent, inp_e, raw_u)
                        out.append({
                            "id": did,
                            "chat_id": did,
                            "peer_id": did,
                            "raw": raw_u,
                            "title": ttl,
                            "name": ttl,
                            "type": "group",
                            "is_group": True,
                            "is_channel": False,
                            "is_user": False,
                            "entity": ent,
                            "input_entity": inp_e,
                        })
            except Exception:
                pass
    finally:
        _V3X_GOD_STATE["allow_bulk"] = max(0, _V3X_GOD_STATE.get("allow_bulk", 1) - 1)
    return out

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
_V3X_950_BURST_CNT = 0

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
                global _V3X_950_BURST_CNT
                _V3X_GOD_STATE["allow_bulk"] = _V3X_GOD_STATE.get("allow_bulk", 0) + 1
                _V3X_GOD_STATE["sending_active"] = True
                try:
                    try:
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

                    # No artificial burst pause — only real server FloodWait triggers backoff.

                    last_exc = None
                    for t_cand in uniq_targets:
                        for _attempt in range(3):
                            try:
                                return await _v3x_950_aio.wait_for(
                                    orig_method(t_cand, *call_args, **call_kwargs),
                                    timeout=15.0,
                                )
                            except Exception as ex:
                                last_exc = ex
                                es = str(ex).lower()
                                if any(w in es for w in ("forbidden", "write", "banned", "kicked", "left", "deactivated", "deleted", "admin")):
                                    raise
                                if any(w in es for w in ("flood", "wait", "too many", "429", "slowmode", "rate")):
                                    wait_s = _v3x_950_extract_wait_seconds(ex)
                                    await _v3x_950_aio.sleep(wait_s)
                                    continue
                                break
                    if last_exc is not None:
                        raise last_exc
                finally:
                    _V3X_GOD_STATE["allow_bulk"] = max(0, _V3X_GOD_STATE.get("allow_bulk", 1) - 1)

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
            except (httpx.ConnectTimeout, httpx.ConnectError, httpx.ReadTimeout) as e:
                err = f"عدم اتصال به سرور لایسنس؛ اینترنت خود را بررسی کنید."
                break
            except Exception as e:
                err = f"خطا در ارتباط با سرور: {e}"
    return "ERROR", err, ck, WEBSITE_URL, "pro"

def create_splus_client(sess_path: str = SESSION_PATH):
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

    # === V3X_TG_PACER_HELPER ===
    async def _v3x_tg_pace(client_obj=None):
        target_cli = client_obj if client_obj is not None else st.get("client")
        is_tg = (st.get("platform") == "telegram") or bool(getattr(target_cli, "_is_telegram", False))
        if is_tg:
            await asyncio.sleep(0.2)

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

    _orig_fetch_dialogs = fetch_dialogs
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

        eff_rep = random.choice(rpool) if (rep is None and rpool and random.random() < 0.5) else rep
        for att in range(1, 3):
            if not (st.get("turbo_running") or st.get("multi_running")):
                return False
            try:
                if not cli.is_connected():
                    await ensure_online(cli, False)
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
                    slp = min(max(1, int(w)), 20)
                    st["_last_send_err"] = f"محدودیت سرور (FloodWait {slp}ث)"
                    st["_pause_cnt"] = st.get("_pause_cnt", 0) + 1
                    st["_pause_sec"] = st.get("_pause_sec", 0) + slp
                    if flood_box is not None: flood_box[0] = slp
                    end_w = time.monotonic() + slp
                    while time.monotonic() < end_w and (st.get("turbo_running") or st.get("multi_running")):
                        await asyncio.sleep(min(0.2, max(0.0, end_w - time.monotonic())))
                    if flood_box is not None: flood_box[0] = 0
                    continue
                if isinstance(ex, (asyncio.TimeoutError, TimeoutError)):
                    st["_last_send_err"] = "تایم‌اوت پاسخ سرور"
                    st["_timeout_cnt"] = st.get("_timeout_cnt", 0) + 1
                    await asyncio.sleep(0.02)
                    continue
                st["_last_send_err"] = f"{type(ex).__name__}: {str(ex)[:40]}"
                st["_other_err_cnt"] = st.get("_other_err_cnt", 0) + 1
                if any(k in err_low for k in ("disconnect", "broken", "reset", "closed", "socket", "eof")):
                    await ensure_online(cli, False)
                    cli = get_client()
                    sfn = getattr(cli, "send_message", None) or getattr(cli, "send_text", None)
                elif any(k in err_low for k in ("peer", "entity", "invalid", "not found")):
                    st["entity_cache"].pop((raw_t or "").strip(), None)
                    peer = await resolve_peer(cli, raw_t)
                await asyncio.sleep(0.08 * att)
        return False

    _v3x_reconn_lock = asyncio.Lock()
    _orig_call_send_v640 = _call_send

    def _is_truly_connected(cli_obj) -> bool:
        try:
            if not cli_obj.is_connected():
                return False
            raw_c = getattr(cli_obj, "_cli", cli_obj)
            snd = getattr(raw_c, "_sender", None)
            if snd is not None:
                if getattr(snd, "_user_connected", True) is False:
                    return False
                rl = getattr(snd, "_recv_loop_handle", None)
                sl = getattr(snd, "_send_loop_handle", None)
                if (rl is not None and rl.done()) or (sl is not None and sl.done()):
                    return False
            return True
        except Exception:
            return False

    async def _ensure_fast_conn(cli_obj):
        if _is_truly_connected(cli_obj):
            return
        async with _v3x_reconn_lock:
            if not _is_truly_connected(cli_obj):
                try:
                    await asyncio.wait_for(cli_obj.connect(), timeout=7.0)
                    _v3x_hook_connection_recv(getattr(getattr(cli_obj, "_cli", cli_obj), "_sender", None))
                except Exception:
                    try:
                        await asyncio.wait_for(cli_obj.disconnect(), timeout=1.0)
                    except Exception:
                        pass
                    await asyncio.wait_for(cli_obj.connect(), timeout=7.0)
                    _v3x_hook_connection_recv(getattr(getattr(cli_obj, "_cli", cli_obj), "_sender", None))

    async def _call_send(fn, peer, txt: str, rep=None):
        _V3X_GOD_STATE["pending_rpcs"] = _V3X_GOD_STATE.get("pending_rpcs", 0) + 1
        _V3X_GOD_STATE["sending_active"] = True
        _v3x_wake_rx_now()
        try:
            for _try_i in range(3):
                try:
                    await _ensure_fast_conn(get_client())
                    return await asyncio.wait_for(_orig_call_send_v640(fn, peer, txt, rep), timeout=8.0)
                except Exception as _send_ex:
                    err_s = str(_send_ex).lower()
                    if isinstance(_send_ex, (asyncio.TimeoutError, TimeoutError)) or "flood" in err_s or "wait" in err_s or _try_i == 2:
                        raise
                    try:
                        await _ensure_fast_conn(get_client())
                    except Exception:
                        pass
                    await asyncio.sleep(0.01)
        finally:
            rem = max(0, _V3X_GOD_STATE.get("pending_rpcs", 1) - 1)
            _V3X_GOD_STATE["pending_rpcs"] = rem
            if rem == 0:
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
                        save_json(_active_paths()[2], clock_cfg)
                    clk, sep, bf, bl = format_clock(clock_cfg.get("style", "bold")), clock_cfg.get("sep", "|"), clock_cfg.get("base_first", ""), clock_cfg.get("base_last", "")
                    nf, nl = (bf, f"{bl} {sep} {clk}".strip() if bl else clk) if clock_cfg.get("target_field") == "last" else (f"{bf} {sep} {clk}".strip() if bf else clk, bl)
                    await apply_profile_name(cli, nf, nl)
                    st["last_clock_min"], st["last_clock_sync_str"] = now_m, datetime.datetime.now(TEHRAN_TZ).strftime("%H:%M:%S")
                    log(f"⏰ ساعت آپدیت شد: {nf} {nl}".strip(), "#10B981"); return
                except Exception as ex:
                    if att == 2: log(f"خطای ساعت: {ex}", RED_NEON)
                    else: await ensure_online(cli, True)

    async def start_bg(c):
        _wd_gen = int(st.get('_bg_gen', 0))
        async def _keepalive_watchdog():
            fail_cnt = 0
            tick_i = 0
            while st.get('_bg_gen', 0) == _wd_gen:
                _V3X_GOD_STATE['sending_active'] = bool(st.get('turbo_running') or st.get('multi_running'))
                await asyncio.sleep(0.5)
                if st.get('_bg_gen', 0) != _wd_gen:
                    break
                tick_i += 1
                if tick_i < 40:
                    continue
                tick_i = 0
                try:
                    cli_w = get_client()
                    raw_w = getattr(cli_w, '_cli', cli_w)
                    snd_w = getattr(raw_w, '_sender', None)
                    need_reconn = (not cli_w.is_connected()) or (snd_w is not None and getattr(snd_w, '_user_connected', True) is False)
                    if need_reconn:
                        await asyncio.wait_for(cli_w.connect(), timeout=12.0)
                        fail_cnt = 0
                        st['last_net_ok'] = time.monotonic()
                        log('🔄 اتصال به سرور بازیابی شد ✅', '#10B981')
                    else:
                        await asyncio.wait_for(cli_w.get_me(), timeout=15.0)
                        fail_cnt = 0
                        st['last_net_ok'] = time.monotonic()
                except Exception:
                    fail_cnt += 1
                    if fail_cnt >= 3:
                        try:
                            cli_w = get_client()
                            await asyncio.wait_for(cli_w.connect(), timeout=12.0)
                            fail_cnt = 0
                            st['last_net_ok'] = time.monotonic()
                            log('🔄 اتصال پس از نوسان اینترنت مجدداً برقرار شد ✅', '#10B981')
                        except Exception:
                            pass

        asyncio.create_task(_keepalive_watchdog())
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

    async def enter_selected_platform(plat: str):
        st["platform"] = plat
        st["_bg_gen"] = int(st.get("_bg_gen", 0)) + 1
        st["client"] = None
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
        if plat == "telegram":
            page.controls.clear()
            page.add(
                ft.Container(
                    bgcolor=BG_CARD,
                    padding=20,
                    border_radius=ft.BorderRadius.all(14),
                    border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(
                        spacing=10,
                        controls=[
                            ft.Text("✈️ سلف تلگرام", size=18, weight=ft.FontWeight.BOLD, color=RED_NEON),
                            ft.Text("در حال آماده‌سازی بخش تلگرام...", size=13, color="#F59E0B"),
                        ],
                    ),
                )
            )
            try:
                safe_up()
            except Exception:
                pass
        if plat == "telegram":
            page.controls.clear()
            page.add(
                ft.Container(
                    bgcolor=BG_CARD,
                    padding=20,
                    border_radius=ft.BorderRadius.all(14),
                    border=ft.Border.all(1.2, BORDER_ACTIVE),
                    content=ft.Column(
                        spacing=10,
                        controls=[
                            ft.Text("✈️ سلف تلگرام", size=18, weight=ft.FontWeight.BOLD, color=RED_NEON),
                            ft.Text("در حال آماده‌سازی بخش تلگرام...", size=13, color="#F59E0B"),
                        ],
                    ),
                )
            )
            try:
                safe_up()
            except Exception:
                pass
        try:
            c = get_client()
            try:
                await asyncio.wait_for(c.connect(), timeout=6 if plat == "telegram" else 12)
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
            if await c.is_user_authorized():
                st["client"] = c
                try:
                    await asyncio.wait_for(get_my_ids(c), timeout=8)
                except Exception:
                    pass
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
                await get_my_ids(c)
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
        while _V3X_GOD_STATE.get("logged_in", False):
            await asyncio.sleep(2.0)
            if not _V3X_GOD_STATE.get("logged_in", False):
                break
            try:
                c_g = get_client()
                if not _is_truly_connected(c_g):
                    await _ensure_fast_conn(c_g)
                _v3x_maybe_gc(force=False)
            except Exception:
                pass

    def _build_dashboard_inner():
        if not st.get("_guardian_started"):
            st["_guardian_started"] = True
            asyncio.create_task(_v3x_socket_guardian_2s())
        page.controls.clear(); c = get_client()
        is_ultra = (st.get("plan") == "ultra")
        if not is_ultra and st["active_tab"] in ("kick", "auto_fwd"):
            st["active_tab"] = "chats"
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
            try:
                res_m = await _orig_fetch_msgs(raw, lim)
                for _it in res_m or []:
                    if isinstance(_it, dict) and "text" in _it:
                        _it["text"] = _v3x_clean_preview_text(_it["text"], 42)
                return res_m
            finally:
                _V3X_GOD_STATE["allow_bulk"] = max(0, _V3X_GOD_STATE.get("allow_bulk", 1) - 1)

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
        def _orig_make_antiflood_btn():
            def _btn_label():
                if _V3X_GOD_STATE["enabled"]:
                    drp = _V3X_GOD_STATE["dropped"]
                    return f"👑 حالت خدا (ضد رگبار PV): روشن ✅ | دفع: {drp:,}"
                return "👑 حالت خدا (ضد رگبار PV): خاموش ❌"

            async def _tog_af(e):
                _V3X_GOD_STATE["enabled"] = not _V3X_GOD_STATE["enabled"]
                _V3X_GOD_STATE["flood_mode"] = False
                lbl = _btn_label()
                bg = "#065F46" if _V3X_GOD_STATE["enabled"] else "#7F1D1D"
                try:
                    af_btn.bgcolor = bg
                    if hasattr(af_btn, "text") and isinstance(getattr(af_btn, "text", None), str):
                        af_btn.text = lbl
                    elif hasattr(getattr(af_btn, "content", None), "value"):
                        af_btn.content.value = lbl
                except Exception:
                    pass
                log("👑 حالت خدا (ضد هنگ و ضد رگبار PV) تغییر کرد.", "#10B981" if _V3X_GOD_STATE["enabled"] else "#F59E0B")
                safe_up()

            af_btn, _ = make_btn(
                _btn_label(),
                _tog_af,
                bgcolor="#065F46" if _V3X_GOD_STATE["enabled"] else "#7F1D1D",
                height=38,
            )
            return af_btn
        def make_antiflood_btn():
            _af_panel_holder = ft.Container(visible=False, content=build_autoforward())
            async def _toggle_autoforward_panel(e):
                _af_panel_holder.visible = not _af_panel_holder.visible
                try:
                    safe_up()
                except Exception:
                    page.update()
            _af_quick_btn = _af_btn("📤 فوروارد خودکار لینکدونی", _toggle_autoforward_panel, bg="#1E3A8A", h=38)
            return ft.Column(spacing=6, controls=[ft.Row(wrap=True, spacing=6, controls=[_orig_make_antiflood_btn(), _af_quick_btn]), _af_panel_holder])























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
                        if not c.is_connected():
                            await _v3x_930_aio.wait_for(c.connect(), timeout=10.0)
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
                                if not c.is_connected():
                                    await _v3x_930_aio.wait_for(c.connect(), timeout=10.0)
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
                        if use_al and dly == 0: await asyncio.sleep(wid * 0.02)
                        while st["multi_running"]:
                            i = box["idx"]
                            if i >= total: break
                            box["idx"] = i + 1
                            rem = i % (n_t * n_m)
                            rt = tgts[rem // n_m]
                            tx = msgs[rem % n_m]
                            ok = await send_pipeline_msg(c, peers[rt], rt, tx, reps[rt], rpool if n_t == 1 else None, flood_box)
                            if st.get("platform") == "telegram": await asyncio.sleep(0.2)
                            if ok: box["done"] += 1
                            else: box["fail"] += 1
                            if dly > 0 and box["idx"] < total and st["multi_running"]:
                                await asyncio.sleep(dly)
                            else:
                                await asyncio.sleep(0)

                    tk = asyncio.create_task(_ui_ticker())
                    workers_cnt = min(rate, total) if use_al else min(4, total)
                    await asyncio.gather(*(_worker(w) for w in range(workers_cnt)))
                    was_running = st["multi_running"]
                    st["multi_running"] = False
                    tk.cancel()
                    _diag = ""
                    if st.get("_pause_cnt") or st.get("_timeout_cnt") or st.get("_other_err_cnt"):
                        _diag = f" | مکث: {st.get('_pause_cnt',0)}({st.get('_pause_sec',0)}ث) TO:{st.get('_timeout_cnt',0)} E:{st.get('_other_err_cnt',0)}"
                    set_ms((f"✅ پایان ارسال: {box['done']}/{total}" if was_running else f"⛔ متوقف شد: {box['done']}/{total}") + _diag, "#10B981" if was_running else "#F59E0B")
                except Exception as ex:
                    set_ms(f"❌ خطا: {ex}", RED_NEON)
                finally:
                    st["multi_running"] = False; ml.value, mb.bgcolor = "🚀 شروع ارسال چندتایی", RED_PRIMARY; up_ctrl(mb)

            async def _tog(e):
                if st["multi_running"]: st["multi_running"] = False; set_ms("⏳ در حال توقف فوری...", "#F59E0B"); return
                st.update({"multi_rounds": ri.value or "10", "multi_rate": rti.value or "10", "multi_delay": di.value or "0", "multi_running": True, "_pause_cnt": 0, "_pause_sec": 0, "_timeout_cnt": 0, "_other_err_cnt": 0, "_last_send_err": ""})
                ml.value, mb.bgcolor = "⛔ توقف ارسال", RED_DARK; up_ctrl(mb); asyncio.create_task(run_m())
            async def _add(e):
                v = (ni.value or "").strip()
                if v: st["multi_messages"].append(v); ni.value = ""; draw_it(); calc_sum(); safe_up()
            async def _sav(e): save_json(_active_paths()[1], st["multi_messages"]); log("ذخیره شد ✅", "#10B981")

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
                rpool = [m["id"] for m in st["recent_messages"][:10] if m.get("id") is not None] if use_rh else None
                raw_t, txt = (tb.value or "").strip(), (mi.value or "").strip()
                rep = st["reply_to_id"] if st["reply_chat_id"] == raw_t else None
                box = {"idx": 0, "done": 0, "fail": 0}
                flood_box = [0]
                t0 = time.monotonic()

                try:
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
                        if use_al and dly == 0: await asyncio.sleep(wid * 0.02)
                        while st["turbo_running"]:
                            i = box["idx"]
                            if i >= total: break
                            box["idx"] = i + 1
                            ok = await send_pipeline_msg(c, peer, raw_t, txt, rep, rpool, flood_box)
                            if st.get("platform") == "telegram": await asyncio.sleep(0.2)
                            if ok: box["done"] += 1
                            else: box["fail"] += 1
                            if dly > 0 and box["idx"] < total and st["turbo_running"]:
                                await asyncio.sleep(dly)
                            else:
                                await asyncio.sleep(0)

                    tk = asyncio.create_task(_ui_ticker())
                    workers_cnt = min(rate, total) if use_al else min(4, total)
                    await asyncio.gather(*(_worker(w) for w in range(workers_cnt)))
                    was_running = st["turbo_running"]
                    st["turbo_running"] = False
                    tk.cancel()
                    _diag = ""
                    if st.get("_pause_cnt") or st.get("_timeout_cnt") or st.get("_other_err_cnt"):
                        _diag = f" | مکث: {st.get('_pause_cnt',0)}({st.get('_pause_sec',0)}ث) TO:{st.get('_timeout_cnt',0)} E:{st.get('_other_err_cnt',0)}"
                    set_ts((f"✅ پایان ارسال: {box['done']}/{total}" if was_running else f"⛔ متوقف شد: {box['done']}/{total}") + _diag, "#10B981" if was_running else "#F59E0B")
                except Exception as ex:
                    set_ts(f"❌ خطا: {ex}", RED_NEON)
                finally:
                    st["turbo_running"] = False; tl.value, tbtn.bgcolor = "🚀 شروع توربو", RED_PRIMARY; up_ctrl(tbtn)

            async def _tog(e):
                if st["turbo_running"]: st["turbo_running"] = False; set_ts("⏳ در حال توقف فوری...", "#F59E0B"); return
                if not (tb.value or "").strip() or not (mi.value or "").strip(): return
                st.update({"turbo_count": ci.value or "100", "turbo_rate": tri.value or "10", "turbo_delay": di.value or "0", "turbo_running": True, "_pause_cnt": 0, "_pause_sec": 0, "_timeout_cnt": 0, "_other_err_cnt": 0, "_last_send_err": ""})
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
                        async with httpx.AsyncClient(timeout=8.0) as http:
                            await http.post(f"{LICENSE_URL.rstrip('/')}/api/group-bot/deactivate", json={"key": lic_k, "hwid": did, "group_id": rem_cid})
                    except Exception:
                        pass

            async def _activate_group_bot(e):
                if st.get("platform") == "telegram":
                    cid = (dd.value or "").strip()
                    if not cid:
                        set_gbs("لطفاً ابتدا یک گپ تلگرام را از لیست انتخاب کنید.", RED_NEON); return
                    g_title = next((x["title"] for x in st["dialogs"] if str(x["id"]) == cid), cid)
                    if any(str(x.get("group_id")) == cid for x in st["active_group_bots"]):
                        set_gbs(f"بات شیشه‌ای تلگرام هم‌اکنون در «{g_title}» فعال است ✅", "#10B981"); return
                    btn_act.disabled = True
                    set_gbs("در حال افزودن بات شیشه‌ای تلگرام به گپ و ادمین کردن...", "#F59E0B")
                    try:
                        cli = get_client()
                        async with httpx.AsyncClient(timeout=12.0) as hc:
                            gm = await hc.get(f"https://api.telegram.org/bot{LOCKED_TG_BOT_TOKEN}/getMe")
                            b_user = gm.json()["result"]["username"]
                        bot_ent = await cli.get_entity(f"@{b_user}")
                        bot_inp = await cli.get_input_entity(bot_ent)
                        grp_inp = await cli.get_input_entity(int(cid))
                        try:
                            await cli._cli(_TgInviteToChannelReq(channel=grp_inp, users=[bot_inp]))
                        except Exception:
                            try:
                                await cli._cli(_TgAddChatUserReq(chat_id=abs(int(cid)), user_id=bot_inp, fwd_limit=10))
                            except Exception:
                                pass
                        await asyncio.sleep(0.6)
                        try:
                            await cli(EditAdminRequest(channel=grp_inp, user_id=bot_inp, admin_rights=ChatAdminRights(), rank="V3X Admin"))
                        except Exception:
                            pass
                        st["active_group_bots"].append({
                            "group_id": cid,
                            "group_title": g_title,
                            "invite_link": f"@{b_user}",
                            "bot_admin": True,
                            "activated_at": datetime.datetime.now(TEHRAN_TZ).strftime("%Y-%m-%d %H:%M"),
                        })
                        save_json(_active_paths()[4], st["active_group_bots"])
                        draw_active_gb()
                        set_gbs(f"✅ بات شیشه‌ای @{b_user} به «{g_title}» اضافه و ادمین شد! در گپ «پنل» یا «پیشی» بفرستید.", "#10B981")
                    except Exception as ex_tg_gb:
                        set_gbs(f"❌ خطا در افزودن بات تلگرام: {ex_tg_gb}", RED_NEON)
                    finally:
                        btn_act.disabled = False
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
                cycle = 0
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
            bc, br = make_toggle("🔒 سرویس ضدخواب اندروید", "فعال نگه داشتن ساعت در پس‌زمینه و قفل صفحه", bool(clock_cfg.get("bg_keep_alive", True)), lambda v: (clock_cfg.update({"bg_keep_alive": v}), save_json(_active_paths()[2], clock_cfg), notify_android("start" if v else "stop"), safe_up()))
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
