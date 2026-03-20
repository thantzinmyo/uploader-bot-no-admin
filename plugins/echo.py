import asyncio
import logging
import os
import random
import re
import time
from pathlib import Path

from pyrogram import Client, enums, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from plugins.config import Config
from plugins.database.add import AddUser
from plugins.functions.forcesub import handle_force_subscribe
from plugins.functions.verify import check_verification, get_token
from plugins.functions.display_progress import humanbytes
from plugins.functions.userbot_session import allowed_max_bytes, is_premium
from plugins.functions.big_upload import upload_large_via_dump

cookies_file = 'cookies.txt'

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

VIDEO_EXTS = {'.mp4','.mkv','.webm','.mov','.avi','.flv','.m4v','.3gp'}

def _is_video_name(name: str) -> bool:
    n = (name or '').lower()
    return any(n.endswith(e) for e in VIDEO_EXTS)


def _extract_url_and_meta(message_text: str, entities):
    url = message_text or ""
    file_name = None
    username = None
    password = None

    if "|" in url:
        parts = [p.strip() for p in url.split("|")]
        if len(parts) == 2:
            url, file_name = parts
        elif len(parts) == 4:
            url, file_name, username, password = parts

    if entities:
        for ent in entities:
            if getattr(ent, 'type', None) == 'text_link':
                url = ent.url
                break

    return (url or '').strip(), file_name, username, password


async def _run_cmd(cmd, cwd: Path):
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        cwd=str(cwd),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    out, err = await proc.communicate()
    return proc.returncode, (out or b'').decode(errors='ignore'), (err or b'').decode(errors='ignore')


@Client.on_message(filters.private & filters.regex(pattern=r".*http.*"))
async def echo(bot, update):
    # verify gate
    if update.from_user and update.from_user.id != Config.OWNER_ID:
        if Config.TRUE_OR_FALSE and not await check_verification(bot, update.from_user.id):
            button = [[
                InlineKeyboardButton(
                    "✓⃝ Vᴇʀɪꜰʏ ✓⃝",
                    url=await get_token(bot, update.from_user.id, f"https://telegram.me/{Config.BOT_USERNAME}?start=")
                )
            ], [
                InlineKeyboardButton("🔆 Wᴀᴛᴄʜ Hᴏᴡ Tᴏ Vᴇʀɪꜰʏ 🔆", url=f"{Config.VERIFICATION}")
            ]]
            await update.reply_text(
                text="<b>Pʟᴇᴀsᴇ Vᴇʀɪꜰʏ Fɪʀsᴛ Tᴏ Usᴇ Mᴇ</b>",
                protect_content=True,
                reply_markup=InlineKeyboardMarkup(button)
            )
            return

    if not update.from_user:
        return

    await AddUser(bot, update)

    if Config.UPDATES_CHANNEL:
        fsub = await handle_force_subscribe(bot, update)
        if fsub == 400:
            return

    url, file_name, ytdlp_user, ytdlp_pass = _extract_url_and_meta(update.text or "", update.entities)
    if not url:
        return

    # SILENT MODE: no status/progress messages. Only send final file.

    req_id = ''.join(random.choice('0123456789abcdef') for _ in range(16))
    workdir = Path(Config.DOWNLOAD_LOCATION) / f"{update.from_user.id}_silent_{req_id}"
    workdir.mkdir(parents=True, exist_ok=True)
    # MediaFire not supported
    # MediaFire not supported
    if 'mediafire.com' in url.lower():
        return

    # Default (yt-dlp) branch - silent
    outtmpl = str(workdir / (file_name or '%(title)s.%(ext)s'))
    cmd = [
        'yt-dlp',
        '-c',
        '--no-warnings',
        '--no-check-certificate',
        '--allow-dynamic-mpd',
        '--max-filesize', str(allowed_max_bytes(update.from_user.id)),
        '--no-playlist',
        '-f', 'bestvideo+bestaudio/best',
    ]
    if os.path.exists(cookies_file):
        cmd += ['--cookies', cookies_file]
    if Config.HTTP_PROXY:
        cmd += ['--proxy', Config.HTTP_PROXY]
    if ytdlp_user:
        cmd += ['--username', ytdlp_user]
    if ytdlp_pass:
        cmd += ['--password', ytdlp_pass]

    cmd += [url, '-o', outtmpl]

    rc, _out, err = await _run_cmd(cmd, workdir)
    if rc != 0:
        await update.reply_text("❌ Download failed")
        return

    files = [p for p in workdir.glob('*') if p.is_file()]
    if not files:
        await update.reply_text("❌ Downloaded file not found")
        return

    path = max(files, key=lambda p: p.stat().st_mtime)
    name = path.name
    size = path.stat().st_size
    as_video = _is_video_name(name)

    if size > Config.TG_MAX_FILE_SIZE and is_premium(update.from_user.id):
        try:
            await upload_large_via_dump(bot, update.chat.id, str(path), caption=name, as_video=as_video, status_message=None, ui_meta={'req_id': req_id, 'name': name, 'size_text': humanbytes(size)})
        except Exception:
            await update.reply_text("❌ Upload failed (4GB)")
        return

    try:
        if as_video:
            await bot.send_video(update.chat.id, str(path), caption=name, supports_streaming=True)
        else:
            await bot.send_document(update.chat.id, str(path), caption=name)
    except Exception:
        await update.reply_text("❌ Upload failed")
