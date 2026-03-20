import asyncio
from typing import Optional

from pyrogram import Client

from plugins.config import Config

_user: Optional[Client] = None
_lock = asyncio.Lock()


def has_session() -> bool:
    return bool((Config.USER_SESSION_STRING or '').strip())


def user_client() -> Optional[Client]:
    return _user


def is_admin(uid: int) -> bool:
    return int(uid) == int(Config.OWNER_ID) or int(uid) in set(Config.ADMIN)


def is_premium(uid: int) -> bool:
    return int(uid) == int(Config.OWNER_ID) or int(uid) in set(Config.PREMIUM_USERS)


def allowed_max_bytes(uid: int) -> int:
    return int(Config.PREMIUM_MAX_FILE_SIZE if is_premium(uid) else Config.FREE_USER_MAX_FILE_SIZE)


async def start_user_client():
    global _user
    async with _lock:
        if _user is not None:
            return _user
        if not has_session():
            return None
        if not Config.API_ID or not Config.API_HASH:
            return None
        _user = Client(
            "uploader_user_session",
            api_id=Config.API_ID,
            api_hash=Config.API_HASH,
            session_string=Config.USER_SESSION_STRING,
            workers=200,
        )
        await _user.start()
        return _user


async def stop_user_client():
    global _user
    async with _lock:
        if _user is None:
            return
        try:
            await _user.stop()
        finally:
            _user = None


async def restart_with_session(new_session: str):
    # Persist to SESSION_FILE and restart
    from pathlib import Path
    Path(Config.SESSION_FILE).write_text((new_session or '').strip(), encoding='utf-8')
    Config.USER_SESSION_STRING = (new_session or '').strip()  # type: ignore[attr-defined]
    await stop_user_client()
    return await start_user_client()
