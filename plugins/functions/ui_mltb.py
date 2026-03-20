import time
import shutil
import psutil


def _uptime() -> str:
    try:
        up = int(time.time() - psutil.boot_time())
        d, rem = divmod(up, 86400)
        h, rem = divmod(rem, 3600)
        m, _ = divmod(rem, 60)
        if d:
            return f"{d}d {h}h {m}m"
        return f"{h}h {m}m"
    except Exception:
        return "-"


def _free_disk() -> str:
    try:
        usage = shutil.disk_usage('/')
        return f"{usage.free/1024/1024/1024:.2f} GB"
    except Exception:
        return "-"


def _bar(pct: float, width: int = 10) -> str:
    pct = max(0.0, min(100.0, pct))
    filled = int((pct / 100.0) * width)
    return "▰" * filled + "▱" * (width - filled)


def render(req_id: str, file_name: str, file_size: str, stage_title: str, pct: float,
           speed: str = '-', eta: str = '-', processed: str = '-') -> str:
    cpu = psutil.cpu_percent(interval=None)
    ram = psutil.virtual_memory().percent
    free = _free_disk()
    up = _uptime()

    header = (
        "╔══════════════════════╗\n"
        "⚡ URL UPLOADER X ⚡\n"
        "╚══════════════════════╝"
    )

    lines = [
        header,
        f"📁 File Name : {file_name}",
        f"📦 File Size : {file_size}",
        "",
        stage_title,
        f"{_bar(pct)} {pct:.2f}%",
    ]

    if processed and processed != '-':
        lines.append(f"📊 Processed : {processed}")

    lines += [
        f"🚀 Speed : {speed}",
        f"⏳ ETA : {eta}",
        "━━━━━━━━━━━━━━━━━━",
        f"🖥 CPU Usage : {cpu:.1f}%",
        f"🧠 RAM Usage : {ram:.1f}%",
        f"💾 Free Disk : {free}",
        f"⏱ Uptime : {up}",
        f"🆔 Task ID : /c {req_id}",
    ]

    return "\n".join(lines)
