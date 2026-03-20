import asyncio
import traceback

from plugins.config import Config
from pyrogram.errors import (
    FloodWait,
    UserNotParticipant,
    ChatAdminRequired,
    PeerIdInvalid,
    ChannelInvalid,
)
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def _channel_ref():
    ch = str(Config.UPDATES_CHANNEL or "").strip()
    if not ch:
        return None, None
    if ch.lstrip("-").isdigit():
        return int(ch), None
    if not ch.startswith("@"):  # allow bare username
        ch = "@" + ch
    return ch, "https://t.me/" + ch.lstrip("@")


async def handle_force_subscribe(bot, message):
    if not Config.UPDATES_CHANNEL:
        await bot.send_message(
            chat_id=message.from_user.id,
            text="Updates channel not configured.\nPlease contact the admin.",
            disable_web_page_preview=True,
        )
        return 400

    channel_ref, channel_url = _channel_ref()
    if not channel_ref:
        await bot.send_message(
            chat_id=message.from_user.id,
            text="Updates channel not configured.\nPlease contact the admin.",
            disable_web_page_preview=True,
        )
        return 400

    invite_link = None
    if isinstance(channel_ref, int):
        try:
            invite_link = await bot.create_chat_invite_link(channel_ref)
        except FloodWait as e:
            await asyncio.sleep(e.x)
            return 400
        except (ChatAdminRequired, PeerIdInvalid, ChannelInvalid, KeyError, ValueError):
            invite_link = None

    try:
        user = await bot.get_chat_member(channel_ref, message.from_user.id)
        if user.status == "kicked":
            await bot.send_message(
                chat_id=message.from_user.id,
                text="Sorry, you are banned from using this bot.",
                disable_web_page_preview=True,
            )
            return 400

    except UserNotParticipant:
        join_url = invite_link.invite_link if invite_link else channel_url
        if not join_url:
            await bot.send_message(
                chat_id=message.from_user.id,
                text=(
                    "Bot is not properly configured or missing access to the Updates Channel.\n"
                    "Please contact the admin!"
                ),
                disable_web_page_preview=True,
            )
            return 400

        await bot.send_message(
            chat_id=message.from_user.id,
            text="Please join the Updates Channel to use this bot!",
            reply_markup=InlineKeyboardMarkup(
                [
                    [InlineKeyboardButton("Join Channel", url=join_url)],
                    [InlineKeyboardButton("Refresh", callback_data="refreshForceSub")],
                ]
            ),
        )
        return 400

    except (ChatAdminRequired, PeerIdInvalid, ChannelInvalid) as e:
        # Most common: the bot is not added to the channel (or not admin).
        print("[forcesub] access error:", repr(e))
        await bot.send_message(
            chat_id=message.from_user.id,
            text=(
                "Bot cannot check your channel join status.\n\n"
                "Fix: add this bot to the Updates Channel and promote it as admin (at least permission to invite users).\n"
                f"Channel: {Config.UPDATES_CHANNEL}"
            ),
            disable_web_page_preview=True,
        )
        return 400

    except Exception as e:
        print("[forcesub] unexpected:\n", traceback.format_exc())
        await bot.send_message(
            chat_id=message.from_user.id,
            text="An unexpected error occurred. Please contact support.",
            disable_web_page_preview=True,
        )
        return 400

    return 200
