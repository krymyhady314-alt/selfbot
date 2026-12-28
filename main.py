import asyncio, datetime, hashlib, importlib, inspect, json, os, pkgutil, platform, random, re, sqlite3, subprocess, tempfile, time, urllib.request
import gc as _v3x_gc
import gzip as _v3x_gzip
import importlib as _v3x_imp
import math
import shutil as _v3x_shutil
import socket as _v3x_socket
import ssl as _v3x_ssl
import types as _v3x_types
import unicodedata as _v3x_ud
import urllib.parse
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

APP_VERSION, WEBSITE_URL, LICENSE_URL, CREATOR_ID = "9.6.1", "https://v3xsys.pages.dev/", "https://selfbot-license.krymyhady314.workers.dev", "@V3XSYS"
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
    async def _h(e):
        await fn(e, *args)
    return _h

def boost_sqlite_session(client=None, base_path: str = SESSION_PATH):
    try:
        conn = getattr(getattr(client, "session", None), "_conn", None)
        if conn is not None:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=OFF;")
            conn.execute("PRAGMA temp_store=MEMORY;")
            conn.execute("PRAGMA cache_size=-8000;")
            return
    except Exception:
        pass
    prefix = os.path.basename(base_path)
    for fn in os.listdir(STORAGE_DIR):
        if fn.startswith(prefix) and not fn.endswith(("-wal", "-shm")):
            try:
                con = sqlite3.connect(os.path.join(STORAGE_DIR, fn), timeout=1.0)
                con.execute("PRAGMA journal_mode=WAL;")
                con.execute("PRAGMA synchronous=OFF;")
                con.close()
            except Exception:
                pass

from splusthon import SoroushClient, events, utils
from splusthon.tl.types import (
    ChannelParticipantsAdmins, MessageEntityMentionName, InputMessageEntityMentionName,
    InputUser, ChannelParticipantAdmin, ChannelParticipantCreator, ChatParticipantAdmin,
    ChatParticipantCreator, InputFile, InputMediaUploadedDocument, DocumentAttributeAudio,
    ChatAdminRights,
)
from splusthon.tl.functions.users import GetFullUserRequest
from splusthon.tl.functions.channels import GetParticipantRequest, EditAdminRequest
from splusthon.tl.functions.messages import UpdatePinnedMessageRequest, GetFullChatRequest, DeleteHistoryRequest, SendMediaRequest
from splusthon.tl.functions.upload import SaveFilePartRequest
from splusthon.tl.functions.help import GetConfigRequest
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

LOCKED_TG_BOT_TOKEN = "9210601764:AAGPFdU3ry3F6SBbYjeLTNRKY2SXqkRjdas"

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
                channel=ch, filter=tg_flt, offset=getattr(request, "offset", 0),
                limit=getattr(request, "limit", 100), hash=0,
            ))
        elif r_name == "GetFullChannelRequest":
            return await self._cli(_TgGetFullChannelReq(getattr(request, "channel", None)))
        elif r_name == "GetFullChatRequest":
            return await self._cli(_TgGetFullChatReq(getattr(request, "chat_id", None)))
        elif r_name == "EditAdminRequest":
            ch = getattr(request, "channel", None)
            uid = getattr(request, "user_id", None)
            rights = _TgChatAdminRights(
                change_info=True, post_messages=True, edit_messages=True,
                delete_messages=True, ban_users=True, invite_users=True,
                pin_messages=True, add_admins=False, manage_call=True,
            )
            return await self._cli(_TgEditAdminReq(channel=ch, user_id=uid, admin_rights=rights, rank=getattr(request, "rank", "bot") or "bot"))
        elif r_name == "ExportChatInviteRequest":
            return await self._cli(_TgExportChatInviteReq(peer=getattr(request, "peer", None)))
        elif r_name == "DeleteHistoryRequest":
            return await self._cli(_TgDeleteHistoryReq(
                peer=getattr(request, "peer", None), max_id=getattr(request, "max_id", 0),
                just_clear=getattr(request, "just_clear", False), revoke=getattr(request, "revoke", True),
            ))
        elif r_name == "UpdatePinnedMessageRequest":
            return await self._cli(_TgUpdatePinnedMessageReq(
                peer=getattr(request, "peer", None), id=getattr(request, "id", 0),
                silent=getattr(request, "silent", False),
            ))
        return await self._cli(request, *args, **kwargs)

_V3X_GOD_STATE = {
    "enabled": True, "logged_in": False, "allow_bulk": 0, "pending_rpcs": 0,
    "sending_active": False, "flood_mode": False, "flood_until": 0.0,
    "win_start": 0.0, "win_count": 0, "dropped": 0, "last_ui_flush": 0.0,
    "ui_pending": False, "last_gc": 0.0, "last_yield": 0.0, "_ack_mod": 0, "_wake_ev": None,
}
_V3X_PEER_CACHE = {}
_V3X_NOOP_PACKET = _v3x_types.SimpleNamespace(CONSTRUCTOR_ID=0x00000000, SUBCLASS_OF_ID=0x00000000)
_V3X_SYSTEM_CIDS = frozenset({
    0xf35c6d01, 0x73f1f8dc, 0x62d6b459, 0x347773c5, 0xa7eff811,
    0xedab447b, 0x9ec20908, 0x04deb57d, 0x276d3ec6, 0x809db6df,
})
_V3X_GZIP_CID = 0x3072cfa1

def _v3x_enable_tcp_keepalive(sender_obj):
    try:
        conn = getattr(sender_obj, "_connection", None) or getattr(sender_obj, "connection", None)
        writer = getattr(conn, "_writer", None)
        sock = writer.get_extra_info("socket") if writer is not None else None
        if sock is not None and not getattr(sock, "_v3x_ka_v730", False):
            sock.setsockopt(_v3x_socket.SOL_SOCKET, _v3x_socket.SO_KEEPALIVE, 1)
            for opt_name, val in (("TCP_KEEPIDLE", 10), ("TCP_KEEPINTVL", 5), ("TCP_KEEPCNT", 3), ("TCP_NODELAY", 1)):
                opt = getattr(_v3x_socket, opt_name, None)
                if opt is not None:
                    try: sock.setsockopt(_v3x_socket.IPPROTO_TCP, opt, val)
                    except Exception: pass
            sock._v3x_ka_v730 = True
    except Exception:
        pass

def _v3x_patch_wire_exact_skip():
    for base_pkg in ("splusthon", "telethon"):
        try:
            core_mod = _v3x_imp.import_module(f"{base_pkg}.tl.core")
            mc_cls = getattr(core_mod, "MsgContainer", None)
            if mc_cls is not None and not getattr(mc_cls, "_v3x_mc_v730", False):
                orig_mc_reader = mc_cls.from_reader
                try:
                    tl_msg_cls = getattr(_v3x_imp.import_module(f"{base_pkg}.tl.tlmessage"), "TLMessage", None)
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
                                    kept.append(_tlm(msg_id, seq_no, obj) if _tlm else _v3x_types.SimpleNamespace(msg_id=msg_id, seq_no=seq_no, obj=obj))
                            else:
                                reader.set_position(item_start + msg_len)
                                _V3X_GOD_STATE["dropped"] += 1
                        return cls(kept)
                    except Exception:
                        reader.set_position(start_pos)
                        return _orig(reader)

                mc_cls.from_reader = _zero_copy_skip_container
                mc_cls._v3x_mc_v730 = True
        except Exception:
            pass

def _v3x_install_godmode_shield(cli):
    if cli is None: return cli
    _v3x_patch_wire_exact_skip()
    raw_cli = getattr(cli, "_cli", cli)
    if getattr(raw_cli, "_v3x_god_hooked", False): return cli
    raw_cli._v3x_god_hooked = True
    sender = getattr(raw_cli, "_sender", None)
    if sender is not None:
        _v3x_enable_tcp_keepalive(sender)
        orig_proc = getattr(sender, "_process_message", None)
        if callable(orig_proc):
            def _guarded_process_message(message, *args, **kwargs):
                if message is None or getattr(message, "obj", None) is None:
                    return None
                if _V3X_GOD_STATE.get("enabled", True) and _V3X_GOD_STATE.get("logged_in", False):
                    uname = type(message.obj).__name__
                    if any(k in uname for k in ("Typing", "ReadHistory", "Draft", "UserStatus")):
                        _V3X_GOD_STATE["dropped"] += 1
                        message.obj = _V3X_NOOP_PACKET
                return orig_proc(message, *args, **kwargs)
            sender._process_message = _guarded_process_message
    return cli

_v3x_install_antiflood_shield = _v3x_install_godmode_shield

def _v3x_950_extract_wait_seconds(err_obj) -> int:
    sec = getattr(err_obj, "seconds", None)
    if isinstance(sec, (int, float)) and sec > 0:
        return min(int(sec) + 1, 90)
    m = re.search(r"(?:wait|flood|retry|after|seconds?)[^0-9]{0,12}(\d{1,3})", str(err_obj), re.IGNORECASE)
    return min(int(m.group(1)) + 1, 90) if m else 0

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
    except Exception:
        pass
    parts = [platform.system(), platform.machine(), platform.node()]
    for p in ("ro.product.brand", "ro.product.model", "ro.product.device", "ro.build.id"):
        try:
            out = subprocess.check_output(["getprop", p], stderr=subprocess.DEVNULL, timeout=0.6).decode().strip()
            if out: parts.append(out)
        except Exception: pass
    did = "V3X-" + hashlib.sha256("|".join(parts).encode()).hexdigest()[:16].upper()
    try: open(DEV_FILE, "w", encoding="utf-8").write(did)
    except Exception: pass
    return did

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
    return [f"+{d}", d] if s.startswith("+") else [d, f"+{d}"]

def detect_plan(d: dict, ck: str) -> str:
    for k in ("plan", "tier", "type", "edition", "package", "license_type", "role", "level"):
        val = str(d.get(k) or "").lower().strip()
        if any(x in val for x in ("ultra", "آلترا", "الترا")): return "ultra"
        if any(x in val for x in ("pro", "پرو")): return "pro"
    if d.get("ultra") is True or d.get("is_ultra") is True or "ULTRA" in ck.upper():
        return "ultra"
    return "pro"

async def check_license(raw_key: str, did: str) -> tuple[str, str, str, str, str]:
    ck = clean_key(raw_key)
    if not ck: return "ERROR", "لطفاً کلید لایسنس را وارد کنید.", "", WEBSITE_URL, "pro"
    payload = {"action": "verify", "source": "app", "key": ck, "license": ck, "hwid": did, "device_id": did, "app_version": APP_VERSION}
    base, err = LICENSE_URL.rstrip("/"), "عدم اتصال به سرور لایسنس؛ اینترنت خود را بررسی کنید."
    async with httpx.AsyncClient(timeout=6.0, follow_redirects=True) as http:
        for mode, url in (("POST", f"{base}/api/verify"), ("POST", f"{base}/verify"), ("GET", f"{base}/verify"), ("GET", base)):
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
                    return "OK", str(d.get("message") or d.get("msg") or "لایسنس تایید شد ✅"), ck, upd, detect_plan(d, ck)
                msg = d.get("message") or d.get("error") or d.get("reason") or d.get("msg")
                if msg: return "ERROR", str(msg), ck, upd, "pro"
            except Exception as e:
                err = f"خطا در ارتباط با سرور: {e}"
    return "ERROR", err, ck, WEBSITE_URL, "pro"

def create_splus_client(sess_path: str = SESSION_PATH):
    if sess_path == TG_SESSION_PATH or "v3x_tg_" in os.path.basename(sess_path):
        return _v3x_install_antiflood_shield(_V3XTelegramCompatClient(sess_path))
    import splusthon
    cls = next((getattr(splusthon, n) for n in ("SPlusClient", "Client", "SoroushClient", "UserClient") if inspect.isclass(getattr(splusthon, n, None))), None)
    if cls is None:
        raise RuntimeError("کلاس کلاینت در splusthon یافت نشد")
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
    req = getattr(importlib.import_module("splusthon.tl.functions.account"), "UpdateProfileRequest", None)
    if req:
        await asyncio.wait_for(c(req(first_name=first, last_name=last)), timeout=8.0)

async def to_list(res, timeout: float = 10.0) -> list:
    if res is None: return []
    if hasattr(res, "__aiter__"):
        return [x async for x in res]
    if inspect.isawaitable(res):
        res = await asyncio.wait_for(res, timeout=timeout)
    return list(res) if res is not None else []

def extract_all_uids(obj) -> set[str]:
    out = set()
    if obj is None: return out
    if isinstance(obj, (int, str)):
        s = str(obj).strip()
        if s and s != "0": out.add(s)
        return out
    if isinstance(obj, dict):
        for k in ("member_guid", "user_guid", "user_id", "id", "guid", "peer_id"):
            if obj.get(k): out.add(str(obj[k]).strip())
        return out
    for k in ("member_guid", "user_guid", "user_id", "id", "guid"):
        v = getattr(obj, k, None)
        if isinstance(v, (int, str)) and str(v).strip() not in ("", "0"):
            out.add(str(v).strip())
    return out

def make_btn(label: str, on_click, bgcolor: str = RED_PRIMARY, color: str = TEXT_WHITE, height: int = 40, kind: str = "filled", expand: bool = False):
    lbl = ft.Text(label, color=color, weight=ft.FontWeight.W_600, size=12)
    if kind == "outlined": return ft.OutlinedButton(content=lbl, on_click=on_click, height=height, expand=expand), lbl
    if kind == "text": return ft.TextButton(content=lbl, on_click=on_click, expand=expand), lbl
    return ft.ElevatedButton(content=lbl, bgcolor=bgcolor, color=color, height=height, on_click=on_click, expand=expand), lbl

def make_toggle(title: str, sub: str, init: bool, on_toggle):
    ref = {"val": bool(init)}
    bt = ft.Text("✅ روشن" if ref["val"] else "⭕ خاموش", size=12, weight=ft.FontWeight.BOLD, color="#10B981" if ref["val"] else RED_NEON)
    bb = ft.Container(padding=ft.Padding.symmetric(horizontal=12, vertical=6), border_radius=ft.BorderRadius.all(10), bgcolor="#06281E" if ref["val"] else "#26080E", border=ft.Border.all(1.5, "#10B981" if ref["val"] else RED_NEON), content=bt)
    card = ft.Container(padding=ft.Padding.all(11), border_radius=ft.BorderRadius.all(12), ink=True, bgcolor="#0C1F1A" if ref["val"] else "#180A10", border=ft.Border.all(1.5, "#10B981" if ref["val"] else BORDER_ACTIVE), content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, spacing=8, controls=[ft.Column(spacing=2, expand=True, controls=[ft.Text(title, size=13, weight=ft.FontWeight.BOLD, color=TEXT_WHITE), ft.Text(sub, size=11, color=TEXT_MUTED)]), bb]))
    async def _clk(e):
        ref["val"] = not ref["val"]
        v = ref["val"]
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
    now_t = datetime.datetime.now(TEHRAN_TZ)

    st = {
        "client": None, "platform": "soroush", "plan": "pro", "my_ids": set(),
        "phone": "", "hash": None, "need_2fa": False, "bg_started": False,
        "last_clock_min": "", "last_clock_sync_str": "هنوز آپدیت نشده", "last_net_ok": 0.0,
        "active_tab": "chats", "dialogs": [], "dialogs_loading": True, "on_dlg_cb": None,
        "active_target": "", "entity_cache": {}, "dialog_entities": {},
        "multi_messages": load_json(SAVED_MSGS_FILE, ["سلام!", "چطوری؟", "پیام تست V3X"]),
        "multi_rounds": "10", "multi_rate": "10", "multi_delay": "0", "multi_running": False, "multi_status": "آماده ارسال چندتایی",
        "turbo_count": "100", "turbo_rate": "10", "turbo_delay": "0", "turbo_running": False, "turbo_status": "آماده ارسال توربو",
        "chan_target_id": "", "chan_clip_path": "", "chan_caption": "", "chan_media_url": "",
        "chan_tasks": load_json(CHAN_SCHED_FILE, []), "chan_status": "کانال و زمان انتشار را تنظیم کنید",
        "gbot_target_id": "", "gbot_status": "گپ مورد نظر را انتخاب و تایید کنید",
        "active_group_bots": [], "fwd_status": "آماده شروع فوروارد خودکار",
    }

    def _active_paths():
        if st.get("platform") == "telegram":
            return TG_SESSION_PATH, TG_SAVED_MSGS_FILE, TG_CLOCK_CFG_FILE, TG_CHAN_SCHED_FILE, TG_GRP_BOT_FILE
        return SESSION_PATH, SAVED_MSGS_FILE, CLOCK_CFG_FILE, CHAN_SCHED_FILE, GRP_BOT_FILE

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
        if st["client"] is None:
            st["client"] = create_splus_client(_active_paths()[0])
        return st["client"]

    async def get_my_ids(c) -> set[str]:
        if st["my_ids"]: return st["my_ids"]
        try:
            me = await asyncio.wait_for(c.get_me(), timeout=6.0)
            st["my_ids"] = extract_all_uids(me)
        except Exception:
            pass
        return st["my_ids"]

    async def ensure_online(c, reset: bool = False) -> bool:
        async with rec_lock:
            if c.is_connected() and not reset:
                return True
            try:
                if not c.is_connected():
                    await asyncio.wait_for(c.connect(), timeout=8.0)
                conn_badge.value, conn_badge.color = "🟢 متصل", "#10B981"
                st["last_net_ok"] = time.monotonic()
                return True
            except Exception:
                conn_badge.value, conn_badge.color = "🔴 قطع اتصال", RED_NEON
                return False

    async def resolve_peer(c, raw: str):
        k = (raw or "").strip()
        if not k: return None
        ckey = (id(c), k)
        if ckey in _V3X_PEER_CACHE: return _V3X_PEER_CACHE[ckey]
        p = int(k) if k.lstrip("-").isdigit() else k
        for mn in ("get_input_entity", "get_entity"):
            fn = getattr(c, mn, None)
            if callable(fn):
                try:
                    ent = await asyncio.wait_for(fn(p), timeout=5.0)
                    if ent is not None:
                        _V3X_PEER_CACHE[ckey] = ent
                        return ent
                except Exception:
                    pass
        return p

    async def fetch_dialogs(lim: int = 120) -> list[dict]:
        c = get_client()
        st["dialogs_loading"] = True
        items = []
        try:
            await ensure_online(c)
            fn = getattr(c, "get_dialogs", None)
            raw_items = await to_list(fn(limit=lim)) if callable(fn) else []
            for d in raw_items:
                ent = getattr(d, "entity", None)
                inp = getattr(d, "input_entity", None)
                cid = getattr(d, "id", None) or (getattr(ent, "id", None) if ent else None)
                if cid is None: continue
                title = getattr(d, "name", None) or getattr(d, "title", None) or str(cid)
                cs = str(cid)
                st["entity_cache"][cs] = inp or ent
                st["dialog_entities"][cs] = {"entity": ent, "input": inp, "raw_id": getattr(ent, "id", None) if ent else None}
                iu, ig, ic = getattr(d, "is_user", None), getattr(d, "is_group", None), getattr(d, "is_channel", None)
                kind = "pv" if iu else ("channel" if (ic and not ig) else "group")
                items.append({"id": cs, "title": str(title), "kind": kind})
        except Exception as ex:
            log(f"خطا در دریافت چت‌ها: {ex}", RED_NEON)
        st["dialogs_loading"], st["dialogs"] = False, items
        if callable(st.get("on_dlg_cb")):
            st["on_dlg_cb"]()
        return items

    async def send_pipeline_msg(c, peer, text: str, rep=None) -> tuple[bool, int]:
        sfn = getattr(c, "send_message", None)
        if not callable(sfn) or not (text or "").strip():
            return False, 0
        try:
            if rep is not None:
                await asyncio.wait_for(sfn(peer, text.strip(), reply_to=rep), timeout=5.0)
            else:
                await asyncio.wait_for(sfn(peer, text.strip()), timeout=5.0)
            return True, 0
        except Exception as ex:
            return False, _v3x_950_extract_wait_seconds(ex)

    async def send_channel_post(c, raw_cid: str, clip_path: str, caption: str, media_url: str = "") -> tuple[bool, str]:
        try:
            cli = get_client()
            await ensure_online(cli)
            peer = await resolve_peer(cli, raw_cid)
            cap = (caption or "").strip()
            cp = (clip_path or "").strip()
            if cp:
                up = await _v3x_direct_upload(cli, cp)
                await asyncio.wait_for(cli.send_file(peer, up, caption=cap), timeout=60.0)
                return True, "رسانه در کانال منتشر شد ✅"
            full_txt = f"{cap}\n{media_url}".strip() if (cap and media_url) else (media_url or cap)
            if not full_txt:
                return False, "محتوایی برای ارسال وارد نشده است."
            await asyncio.wait_for(cli.send_message(peer, full_txt), timeout=12.0)
            return True, "پست در کانال منتشر شد ✅"
        except Exception as ex:
            return False, f"خطا: {ex}"

    async def sync_clock(c, force: bool = False):
        if not clock_cfg.get("enabled"): return
        now_m = datetime.datetime.now(TEHRAN_TZ).strftime("%H:%M")
        if (not force and st["last_clock_min"] == now_m) or clk_lock.locked(): return
        async with clk_lock:
            try:
                me = await asyncio.wait_for(c.get_me(), timeout=7.0)
                bf = clock_cfg.get("base_first") or strip_clock(getattr(me, "first_name", "") or "")
                bl = clock_cfg.get("base_last") or strip_clock(getattr(me, "last_name", "") or "")
                clk = format_clock(clock_cfg.get("style", "bold"))
                sep = clock_cfg.get("sep", "|")
                nf, nl = (bf, f"{bl} {sep} {clk}".strip() if bl else clk) if clock_cfg.get("target_field") == "last" else (f"{bf} {sep} {clk}".strip() if bf else clk, bl)
                await apply_profile_name(c, nf, nl)
                st["last_clock_min"] = now_m
                st["last_clock_sync_str"] = datetime.datetime.now(TEHRAN_TZ).strftime("%H:%M:%S")
            except Exception as ex:
                log(f"خطای ساعت: {ex}", RED_NEON)

    async def start_bg(c):
        if st["bg_started"]: return
        st["bg_started"] = True
        async def _loop():
            while st["client"] is not None:
                try:
                    if not (st["turbo_running"] or st["multi_running"]):
                        await sync_clock(get_client(), False)
                except Exception:
                    pass
                await asyncio.sleep(3.0)
        asyncio.create_task(_loop())

    def show_update(msg: str, url: str):
        page.controls.clear()
        page.add(ft.Container(bgcolor=BG_CARD, padding=18, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.5, RED_NEON), content=ft.Column(spacing=10, controls=[
            ft.Text("⚠️ این نسخه غیرفعال شده است", size=18, weight=ft.FontWeight.BOLD, color=RED_NEON),
            ft.Text(msg, size=13, color=TEXT_WHITE),
            ft.TextField(label="آدرس رسمی", value=url or WEBSITE_URL, read_only=True, bgcolor=BG_INPUT),
        ])), footer_box())
        safe_up()

    async def enter_selected_platform(plat: str):
        st["platform"] = plat
        st["client"] = None
        st["dialogs"] = []
        _, sm_f, ck_f, ch_f, gb_f = _active_paths()
        clock_cfg.update(load_json(ck_f, clock_cfg))
        st["multi_messages"] = load_json(sm_f, st["multi_messages"])
        st["chan_tasks"] = load_json(ch_f, [])
        st["active_group_bots"] = load_json(gb_f, [])
        try:
            c = get_client()
            await asyncio.wait_for(c.connect(), timeout=8.0)
            if await c.is_user_authorized():
                await get_my_ids(c)
                await start_bg(c)
                show_dashboard()
                return
        except Exception as ex:
            if plat == "telegram":
                show_phone(f"وضعیت تلگرام: {ex}")
                return
        show_phone()

    def show_platform_selector():
        page.controls.clear()
        b_tg, _ = make_btn("✈️ سلف تلگرام", lambda e: asyncio.create_task(enter_selected_platform("telegram")), bgcolor=RED_PRIMARY, height=52)
        b_sp, _ = make_btn("💬 سلف سروش پلاس", lambda e: asyncio.create_task(enter_selected_platform("soroush")), bgcolor=RED_DARK, height=52)
        page.add(ft.Container(bgcolor=BG_CARD, padding=20, border_radius=ft.BorderRadius.all(16), border=ft.Border.all(1.5, BORDER_ACTIVE), content=ft.Column(spacing=12, controls=[
            ft.Text("V3X SELFBOT", size=22, weight=ft.FontWeight.BOLD, color=RED_NEON, text_align=ft.TextAlign.CENTER),
            b_tg, b_sp,
        ])), footer_box())
        safe_up()

    def show_license(msg: str = ""):
        page.controls.clear()
        inf = ft.Text(msg, size=13, color="#F59E0B")
        kb = ft.TextField(label="کلید لایسنس", value=str(load_json(LIC_FILE, {}).get("key", "")).strip(), bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
        async def _vf(e):
            s, m, ck, u, plan = await check_license(kb.value or "", did)
            if s == "OUTDATED": show_update(m, u); return
            if s != "OK": inf.value, inf.color = f"❌ {m}", RED_NEON; safe_up(); return
            st["plan"] = plan
            save_json(LIC_FILE, {"key": ck, "plan": plan})
            show_platform_selector()
        btn, _ = make_btn("بررسی لایسنس و ورود", _vf, height=46)
        page.add(ft.Container(bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), border=ft.Border.all(1.2, BORDER_ACTIVE), content=ft.Column(spacing=10, controls=[
            ft.Text("V3X SELFBOT", size=22, weight=ft.FontWeight.BOLD, color=RED_NEON),
            ft.TextField(label="شناسه دستگاه", value=did, read_only=True, bgcolor=BG_INPUT),
            kb, btn, inf,
        ])), footer_box())
        safe_up()

    def show_phone(msg: str = ""):
        _V3X_GOD_STATE["logged_in"] = False
        page.controls.clear()
        inf = ft.Text(msg, size=13, color="#F59E0B")
        pb = ft.TextField(label="شماره موبایل", hint_text="+989123456789", bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
        async def _otp(e):
            fmts = normalize_phone_formats(pb.value or "")
            if not fmts: inf.value = "شماره معتبر نیست."; safe_up(); return
            try:
                c = get_client()
                if not c.is_connected(): await c.connect()
                res = await c.send_code_request(fmts[0])
                st["phone"], st["hash"], st["need_2fa"] = fmts[0], getattr(res, "phone_code_hash", None), False
                show_otp()
            except Exception as ex:
                inf.value = f"خطا: {ex}"; safe_up()
        btn, _ = make_btn("ارسال کد تایید", _otp, height=46)
        page.add(ft.Container(bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), content=ft.Column(spacing=10, controls=[pb, btn, inf])), footer_box())
        safe_up()

    def show_otp():
        page.controls.clear()
        inf = ft.Text(f"کد به {st['phone']} ارسال شد.", size=13, color=RED_LIGHT)
        cb = ft.TextField(label="کد تایید", bgcolor=BG_INPUT, border_color=BORDER_ACTIVE)
        async def _cf(e):
            try:
                c = get_client()
                await c.sign_in(phone=st["phone"], code=(cb.value or "").strip(), phone_code_hash=st["hash"])
                await get_my_ids(c)
                await start_bg(c)
                show_dashboard()
            except Exception as ex:
                inf.value = f"خطا: {ex}"; safe_up()
        btn, _ = make_btn("تایید و ورود", _cf, height=46)
        page.add(ft.Container(bgcolor=BG_CARD, padding=16, border_radius=ft.BorderRadius.all(14), content=ft.Column(spacing=10, controls=[cb, btn, inf])), footer_box())
        safe_up()

    def show_dashboard():
        _V3X_GOD_STATE["logged_in"] = True
        page.controls.clear()
        c = get_client()
        is_ultra = (st.get("plan") == "ultra")
        body_host = ft.Column(spacing=10)

        def build_chats():
            tb = ft.TextField(label="آیدی یا شناسه چت", value=st["active_target"], bgcolor=BG_INPUT, on_change=lambda e: st.update({"active_target": (e.control.value or "").strip()}))
            cc = ft.Column(spacing=6, height=180, scroll=ft.ScrollMode.AUTO)
            def draw_c():
                cc.controls.clear()
                for it in st["dialogs"][:40]:
                    cid, title = it["id"], it["title"]
                    cc.controls.append(ft.Container(padding=8, bgcolor=BG_INPUT, border_radius=8, on_click=lambda e, i=cid: (setattr(tb, "value", i), st.update({"active_target": i}), safe_up()), content=ft.Text(f"{title} ({cid})", size=12)))
            st["on_dlg_cb"] = lambda: (draw_c(), safe_up())
            draw_c()
            rb, _ = make_btn("🔄 بروزرسانی چت‌ها", lambda e: asyncio.create_task(fetch_dialogs(200)), height=38)
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, content=ft.Column(spacing=8, controls=[tb, rb, cc]))

        def build_multi():
            tb = ft.TextField(label="مقصد ارسال", value=st["active_target"], bgcolor=BG_INPUT)
            ri = ft.TextField(label="تعداد دور", value=st["multi_rounds"], expand=True, bgcolor=BG_INPUT)
            rti = ft.TextField(label="کانال همزمان", value=st["multi_rate"], expand=True, bgcolor=BG_INPUT)
            di = ft.TextField(label="تاخیر (0=فوری)", value=st["multi_delay"], expand=True, bgcolor=BG_INPUT)
            stat = ft.Text(st["multi_status"], size=12, color="#10B981")

            async def _run(e):
                if st["multi_running"]:
                    st["multi_running"] = False
                    stat.value = "⏹ در حال توقف..."; up_ctrl(stat)
                    return
                st["multi_running"] = True
                _V3X_GOD_STATE["sending_active"] = True
                tgt = (tb.value or "").strip()
                peer = await resolve_peer(c, tgt)
                rounds = max(1, int(ri.value or 1))
                conc = max(1, min(25, int(rti.value or 10)))
                delay = max(0.0, float(di.value or 0))
                sem = asyncio.Semaphore(conc)
                msgs = [m for r in range(rounds) for m in st["multi_messages"] if (m or "").strip()]
                done, failed = 0, 0
                last_ui = 0.0

                async def _worker(txt: str):
                    nonlocal done, failed, last_ui
                    if not st["multi_running"]: return
                    async with sem:
                        if not st["multi_running"]: return
                        ok, _fw = await send_pipeline_msg(c, peer, txt)
                        if ok: done += 1
                        else: failed += 1
                        if delay > 0: await asyncio.sleep(delay)
                        now = time.monotonic()
                        if now - last_ui >= 0.25:
                            last_ui = now
                            stat.value = f"⚡ ارسال‌شده: {done} | ناموفق: {failed}"
                            up_ctrl(stat)

                await asyncio.gather(*[_worker(m) for m in msgs], return_exceptions=True)
                st["multi_running"] = False
                _V3X_GOD_STATE["sending_active"] = False
                stat.value = f"✅ پایان: {done} ارسال / {failed} ناموفق"; up_ctrl(stat)

            btn, _ = make_btn("🚀 شروع ارسال چندتایی", _run, height=42)
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, content=ft.Column(spacing=8, controls=[tb, ft.Row(controls=[ri, rti, di]), btn, stat]))

        def build_turbo():
            tb = ft.TextField(label="مقصد توربو", value=st["active_target"], bgcolor=BG_INPUT)
            mi = ft.TextField(label="متن پیام توربو", bgcolor=BG_INPUT)
            ci = ft.TextField(label="تعداد کل", value=st["turbo_count"], expand=True, bgcolor=BG_INPUT)
            tri = ft.TextField(label="کانال همزمان", value=st["turbo_rate"], expand=True, bgcolor=BG_INPUT)
            di = ft.TextField(label="تاخیر (0=فوری)", value=st["turbo_delay"], expand=True, bgcolor=BG_INPUT)
            stat = ft.Text(st["turbo_status"], size=12, color="#10B981")

            async def _tog(e):
                if st["turbo_running"]:
                    st["turbo_running"] = False
                    stat.value = "⏹ در حال توقف..."; up_ctrl(stat)
                    return
                st["turbo_running"] = True
                _V3X_GOD_STATE["sending_active"] = True
                tgt, txt = (tb.value or "").strip(), (mi.value or "").strip()
                peer = await resolve_peer(c, tgt)
                total = max(1, int(ci.value or 1))
                conc = max(1, min(30, int(tri.value or 10)))
                delay = max(0.0, float(di.value or 0))
                sem = asyncio.Semaphore(conc)
                done, failed = 0, 0
                last_ui = 0.0

                async def _worker():
                    nonlocal done, failed, last_ui
                    if not st["turbo_running"]: return
                    async with sem:
                        if not st["turbo_running"]: return
                        ok, _fw = await send_pipeline_msg(c, peer, txt)
                        if ok: done += 1
                        else: failed += 1
                        if delay > 0: await asyncio.sleep(delay)
                        now = time.monotonic()
                        if now - last_ui >= 0.25:
                            last_ui = now
                            stat.value = f"🚀 {done}/{total} (ناموفق: {failed})"
                            up_ctrl(stat)

                await asyncio.gather(*[_worker() for _ in range(total)], return_exceptions=True)
                st["turbo_running"] = False
                _V3X_GOD_STATE["sending_active"] = False
                stat.value = f"✅ پایان: {done} ارسال / {failed} ناموفق"; up_ctrl(stat)

            btn, _ = make_btn("🚀 شروع توربو", _tog, height=42)
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, content=ft.Column(spacing=8, controls=[tb, mi, ft.Row(controls=[ci, tri, di]), btn, stat]))

        def build_chan_bot():
            cap_in = ft.TextField(label="متن پست کانال", value=st["chan_caption"], bgcolor=BG_INPUT)
            stat = ft.Text(st["chan_status"], size=12, color="#10B981")
            async def _now(e):
                ok, info = await send_channel_post(c, st["chan_target_id"] or st["active_target"], st["chan_clip_path"], cap_in.value or "", st["chan_media_url"])
                stat.value = info; safe_up()
            btn, _ = make_btn("🚀 انتشار فوری در کانال", _now, height=42)
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, content=ft.Column(spacing=8, controls=[cap_in, btn, stat]))

        def build_group_bot():
            stat = ft.Text(st["gbot_status"], size=12, color="#10B981")
            async def _act(e):
                cid = st["gbot_target_id"] or st["active_target"]
                if not cid:
                    stat.value = "❌ ابتدا یک گپ انتخاب کنید."; safe_up(); return
                if st.get("platform") == "telegram":
                    try:
                        async with httpx.AsyncClient(timeout=10.0) as hc:
                            gm = await hc.get(f"https://api.telegram.org/bot{LOCKED_TG_BOT_TOKEN}/getMe")
                            b_user = gm.json()["result"]["username"]
                        bot_ent = await c.get_entity(f"@{b_user}")
                        bot_inp = await c.get_input_entity(bot_ent)
                        grp_inp = await c.get_input_entity(int(cid))
                        await c._cli(_TgInviteToChannelReq(channel=grp_inp, users=[bot_inp]))
                        stat.value = f"✅ بات @{b_user} اضافه شد."
                    except Exception as ex:
                        stat.value = f"❌ خطا: {ex}"
                    safe_up()
                    return
                stat.value = "✅ تنظیمات بات گپ ثبت شد."
                safe_up()
            btn, _ = make_btn("✅ فعال‌سازی بات گپ", _act, height=42)
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, content=ft.Column(spacing=8, controls=[btn, stat]))

        def build_clock():
            cc, cr = make_toggle("⏰ ساعت افق تهران کنار اسم", "روشن/خاموش", bool(clock_cfg.get("enabled", False)), lambda v: (clock_cfg.update({"enabled": v}), save_json(_active_paths()[2], clock_cfg)))
            btn, _ = make_btn("💾 اعمال فوری ساعت", lambda e: asyncio.create_task(sync_clock(c, True)), height=40)
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, content=ft.Column(spacing=8, controls=[cc, btn]))

        def build_auto_forward():
            stat = ft.Text(st["fwd_status"], size=12, color="#10B981")
            return ft.Container(bgcolor=BG_CARD, padding=12, border_radius=12, content=ft.Column(spacing=8, controls=[stat]))

        def render_tab():
            body_host.controls.clear()
            tabs_map = {"chats": build_chats, "multi": build_multi, "turbo": build_turbo, "chan_bot": build_chan_bot, "grp_bot": build_group_bot, "clock": build_clock}
            if is_ultra:
                tabs_map["auto_fwd"] = build_auto_forward
            cur = st["active_tab"] if st["active_tab"] in tabs_map else "chats"
            body_host.controls.append(tabs_map[cur]())

        async def _sw(e, nm: str):
            st["active_tab"] = nm
            render_tab()
            safe_up()

        nav_row = ft.Row(wrap=True, spacing=5, controls=[
            make_btn("💬 چت‌ها", bind_async(_sw, "chats"), height=36)[0],
            make_btn("📨 چندتایی", bind_async(_sw, "multi"), height=36)[0],
            make_btn("🚀 توربو", bind_async(_sw, "turbo"), height=36)[0],
            make_btn("📢 بات کانال", bind_async(_sw, "chan_bot"), height=36)[0],
            make_btn("🛡️ بات گپ", bind_async(_sw, "grp_bot"), height=36)[0],
            make_btn("⏰ ساعت", bind_async(_sw, "clock"), height=36)[0],
        ])
        render_tab()
        page.add(nav_row, body_host, ft.Container(bgcolor=BG_CARD, padding=10, border_radius=12, content=logs), footer_box())
        safe_up()
        asyncio.create_task(fetch_dialogs(100))

    # نمایش فوری صفحه تا هرگز روی صفحه سفید گیر نکند
    saved_lic = load_json(LIC_FILE, {})
    saved = str(saved_lic.get("key", "")).strip()
    if saved:
        st["plan"] = str(saved_lic.get("plan", "pro"))
        show_platform_selector()
        async def _bg_check():
            s, m, _, u, plan = await check_license(saved, did)
            if s == "OUTDATED":
                show_update(m, u)
            elif s == "OK":
                st["plan"] = plan
                save_json(LIC_FILE, {"key": saved, "plan": plan})
        asyncio.create_task(_bg_check())
    else:
        show_license()

if hasattr(ft, "run"):
    ft.run(main)
else:
    ft.app(target=main)
