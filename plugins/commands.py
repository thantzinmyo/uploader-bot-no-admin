import random
import os
import time
import psutil
import shutil
import string
import asyncio
from pyrogram import Client, filters
from asyncio import TimeoutError
from pyrogram.types import Message 
from pyrogram.errors import MessageNotModified
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, CallbackQuery, ForceReply
from plugins.config import Config
from plugins.script import Translation
from pyrogram import Client, filters
from plugins.database.add import AddUser
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from plugins.database.database import db
from plugins.functions.forcesub import handle_force_subscribe
from plugins.settings.settings import OpenSettings
from plugins.config import *
from plugins.functions.verify import verify_user, check_token
from pyrogram import types, errors




@Client.on_message(filters.private & filters.command(["start"]))
async def start(bot, update):
    if Config.UPDATES_CHANNEL:
        fsub = await handle_force_subscribe(bot, update)
        if fsub == 400:
            return
    if len(update.command) != 2:
        await AddUser(bot, update)
        await update.reply_text(
            text=Translation.START_TEXT.format(update.from_user.mention),
            reply_markup=Translation.START_BUTTONS,
        )
        return
    data = update.command[1]
    if data.split("-", 1)[0] == "verify":
        userid = data.split("-", 2)[1]
        token = data.split("-", 3)[2]
        if str(update.from_user.id) != str(userid):
            return await update.reply_text(
                text="<b>Exᴘɪʀᴇᴅ Lɪɴᴋ Oʀ ⵊɴᴠᴀʟɪᴅ Lɪɴᴋ !</b>",
                protect_content=True
            )
        is_valid = await check_token(bot, userid, token)
        if is_valid == True:
            await update.reply_text(
                text=f"<b>Hᴇʏ {update.from_user.mention} 👋,\nʏᴏᴜ Aʀᴇ Sᴜᴄᴄᴇssғᴜʟʟʏ Vᴇʀɪғɪᴇᴅ !\n\nNᴏᴡ Yᴏᴜ Uᴘʟᴏᴀᴅ Fɪʟᴇs Aɴᴅ Vɪᴅᴇᴏs Tɪʟʟ Tᴏᴅᴀʏ Mɪᴅɴɪɢʜᴛ.</b>",
                protect_content=True
            )
            await verify_user(bot, userid, token)
        else:
            return await update.reply_text(
                text="<b>Exᴘɪʀᴇᴅ Lɪɴᴋ Oʀ ⵊɴᴠᴀʟɪᴅ Lɪɴᴋ !</b>",
                protect_content=True
            )



@Client.on_message(filters.command("help", [".", "/"]) & filters.private)
async def help_bot(_, m: Message):
    await AddUser(_, m)
    return await m.reply_text(
        Translation.HELP_TEXT,
        reply_markup=Translation.HELP_BUTTONS,
        disable_web_page_preview=True,
    )

@Client.on_message(filters.command("about", [".", "/"]) & filters.private)
async def aboutme(_, m: Message):
    await AddUser(_, m)
    return await m.reply_text(
        Translation.ABOUT_TEXT,
        reply_markup=Translation.ABOUT_BUTTONS,
        disable_web_page_preview=True,
    )

@Client.on_message(filters.private & filters.reply & filters.text)
async def edit_caption(bot, update):
    await AddUser(bot, update)
    try:
        await bot.send_cached_media(
            chat_id=update.chat.id,
            file_id=update.reply_to_message.video.file_id,
            caption=update.text
        )
    except:
        try:
            await bot.send_cached_media(
                chat_id=update.chat.id,
                file_id=update.reply_to_message.document.file_id,
                caption=update.text
            )
        except:
            pass


@Client.on_message(filters.private & filters.command(["caption"], [".", "/"]))
async def add_caption_help(bot, update):
    await AddUser(bot, update)
    await bot.send_message(
        chat_id=update.chat.id,
        text=Translation.ADD_CAPTION_HELP,
        reply_markup=Translation.BUTTONS,
    )


@Client.on_callback_query(filters.regex('^cancel_download\+'))
async def cancel_cb(c, m):
    await m.answer()
    await m.message.edit(text="Trying to Cancel")
    id = m.data.split("+", 1)[1]
    if id not in Config.DOWNLOAD_LOCATION:
        await m.message.edit("This process already cancelled reason may be bot restarted")
        return
    Config.DOWNLOAD_LOCATION.remove(id)


@Client.on_message(filters.private & filters.command("info", [".", "/"]))
async def info_handler(bot, update):
    if update.from_user.last_name:
        last_name = update.from_user.last_name
    else:
        last_name = "None"
    await update.reply_text(  
        text=Translation.INFO_TEXT.format(update.from_user.first_name, last_name, update.from_user.username, update.from_user.id, update.from_user.mention, update.from_user.dc_id, update.from_user.language_code, update.from_user.status), 
        reply_markup=Translation.BUTTONS,           
        disable_web_page_preview=True
    )




@Client.on_message(filters.private & filters.command(["session_set"]))
async def session_set_cmd(bot, update: Message):
    if int(update.from_user.id) != int(Config.OWNER_ID) and int(update.from_user.id) not in Config.ADMIN:
        return
    parts = (update.text or '').split(maxsplit=1)
    if len(parts) < 2:
        return await update.reply_text("Usage: /session_set <SESSION_STRING>")
    session = parts[1].strip()
    if len(session) < 50:
        return await update.reply_text("Invalid session string")


    # persist session into .env so it survives container rebuilds
    try:
        from pathlib import Path
        envp = Path('.env')
        txt = envp.read_text(encoding='utf-8', errors='ignore') if envp.exists() else ''
        lines = []
        found = False
        for line in txt.splitlines():
            if line.startswith('USER_SESSION_STRING='):
                lines.append('USER_SESSION_STRING=' + session)
                found = True
            else:
                lines.append(line)
        if not found:
            lines.append('USER_SESSION_STRING=' + session)
        envp.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    except Exception:
        pass

    # delete incoming message to avoid leaking session
    try:
        await update.delete()
    except Exception:
        pass

    from plugins.functions.userbot_session import restart_with_session
    try:
        await restart_with_session(session)
        await bot.send_message(update.chat.id, "✅ Session updated and user-client restarted")
    except Exception as e:
        await bot.send_message(update.chat.id, f"❌ Failed: {e}")


@Client.on_message(filters.private & filters.command(["session_status"]))
async def session_status_cmd(bot, update: Message):
    if int(update.from_user.id) != int(Config.OWNER_ID) and int(update.from_user.id) not in Config.ADMIN:
        return
    ok = bool((Config.USER_SESSION_STRING or '').strip())
    dump = (Config.DUMP_CHANNEL or '').strip() or 'NOT_SET'
    await update.reply_text(
        f"Session: {'SET' if ok else 'NOT_SET'}\nDump: {dump}"
    )


@Client.on_message(filters.private & filters.command(["dump_set"]))
async def dump_set_cmd(bot, update: Message):
    if int(update.from_user.id) != int(Config.OWNER_ID) and int(update.from_user.id) not in Config.ADMIN:
        return
    parts = (update.text or '').split(maxsplit=1)
    if len(parts) < 2:
        return await update.reply_text("Usage: /dump_set <channel_id_or_username>")
    val = parts[1].strip()
    # persist via env file
    try:
        from pathlib import Path
        envp = Path('.env')
        txt = envp.read_text(encoding='utf-8', errors='ignore') if envp.exists() else ''
        lines = []
        found = False
        for line in txt.splitlines():
            if line.startswith('DUMP_CHANNEL='):
                lines.append('DUMP_CHANNEL=' + val)
                found = True
            else:
                lines.append(line)
        if not found:
            lines.append('DUMP_CHANNEL=' + val)
        envp.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    except Exception:
        pass
    Config.DUMP_CHANNEL = val  # type: ignore[attr-defined]
    await update.reply_text(f"✅ DUMP_CHANNEL set to: {val}\nRestart not required")



@Client.on_message(filters.private & filters.command(["clean"]))
async def clean_cmd(bot, update: Message):
    if int(update.from_user.id) != int(Config.OWNER_ID) and int(update.from_user.id) not in Config.ADMIN:
        return

    await update.reply_text(
        "❌ Auto-clean မလုပ်နိုင်ပါဘူး (Telegram bot limitation)\n\n"
        "✅ ဖြေရှင်းနည်း:\n"
        "• Bot ပို့ထားတဲ့ message ကို long-press → Delete လုပ်ပါ\n"
        "• နောက်ထပ်အတွက် bot ကို message တစ်ခုပဲထုတ်အောင် already ပြင်ထားပြီးပါပြီ"
    )

