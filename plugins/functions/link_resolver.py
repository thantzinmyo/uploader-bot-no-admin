import os
import re
from urllib.parse import urlparse, parse_qs

DIRECT_EXT_RE = re.compile(r"\.(zip|7z|rar|tar|gz|bz2|xz|apk|exe|msi|pdf|mp4|mkv|mov|mp3|wav|flac|m4a|jpg|jpeg|png|webp|gif|txt|csv|json|epub)$", re.I)
GD_RE = re.compile(r"https?://(?:drive|docs)\.google\.com/", re.I)
MF_RE = re.compile(r"https?://(?:www\.)?mediafire\.com/", re.I)


def looks_like_direct_file_url(url: str) -> bool:
    path = urlparse(url).path or ""
    return bool(DIRECT_EXT_RE.search(path))


def is_gdrive_url(url: str) -> bool:
    return bool(GD_RE.search(url or ""))


def is_mediafire_url(url: str) -> bool:
    return bool(MF_RE.search(url or ""))


def gdrive_file_id(url: str) -> str | None:
    u = urlparse(url)
    qs = parse_qs(u.query)
    if "id" in qs and qs["id"]:
        return qs["id"][0]
    parts = [p for p in u.path.split("/") if p]
    if "d" in parts:
        i = parts.index("d")
        if i + 1 < len(parts):
            return parts[i + 1]
    return None


def filename_from_url(url: str) -> str | None:
    name = os.path.basename(urlparse(url).path or "")
    return name or None
