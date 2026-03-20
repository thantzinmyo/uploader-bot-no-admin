import time

from plugins.config import Config
from plugins.functions.userbot_session import start_user_client
from plugins.functions.display_progress import humanbytes
from plugins.functions.ui_mltb import render


def _dump_ref():
    d = (Config.DUMP_CHANNEL or '').strip()
    if not d:
        return None
    if d.lstrip('-').isdigit():
        return int(d)
    if not d.startswith('@'):
        d = '@' + d
    return d


async def _progress_upload(current, total, meta):
    msg = meta.get('status_message')
    if not msg:
        return
    start = meta['start']
    last = meta.get('last', 0.0)
    now = time.time()
    if (now - last) < 1.0 and current != total:
        return
    meta['last'] = now

    diff = max(now - start, 0.001)
    pct = (current / total * 100.0) if total else 0.0
    speed_bps = current / diff
    eta_s = int((total - current) / speed_bps) if speed_bps > 0 and total else 0

    text = render(
        req_id=meta['req_id'],
        file_name=meta['name'],
        file_size=meta['size_text'],
        stage_title='📤 Uploading Progress',
        pct=pct,
        processed=f"{humanbytes(current)} / {humanbytes(total)}",
        speed=f"{humanbytes(speed_bps)}/s",
        eta=time.strftime('%M:%S', time.gmtime(eta_s)) if eta_s else "-",
    )
    try:
        await msg.edit_text(text, parse_mode='html', disable_web_page_preview=True)
    except Exception:
        pass


async def upload_large_via_dump(
    bot,
    chat_id: int,
    file_path: str,
    caption: str = "",
    thumb: str = None,
    as_video: bool = False,
    duration=None,
    width=None,
    height=None,
    status_message=None,
    ui_meta: dict = None,
):
    dump = _dump_ref()
    if not dump:
        raise RuntimeError('DUMP_CHANNEL not set')

    user = await start_user_client()
    if not user:
        raise RuntimeError('User session not configured')

    meta = ui_meta or {}
    meta.setdefault('status_message', status_message)
    meta.setdefault('start', time.time())
    meta.setdefault('last', 0.0)

    if as_video:
        msg = await user.send_video(
            dump,
            video=file_path,
            caption=caption,
            duration=duration,
            width=width,
            height=height,
            supports_streaming=True,
            thumb=thumb,
            progress=_progress_upload if status_message else None,
            progress_args=(meta,) if status_message else None,
        )
    else:
        msg = await user.send_document(
            dump,
            document=file_path,
            caption=caption,
            thumb=thumb,
            progress=_progress_upload if status_message else None,
            progress_args=(meta,) if status_message else None,
        )

    await bot.copy_message(chat_id=chat_id, from_chat_id=dump, message_id=msg.id)

    try:
        await user.delete_messages(dump, msg.id)
    except Exception:
        pass
