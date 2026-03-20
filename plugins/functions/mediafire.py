import re
import requests

# Find the real download link in MediaFire HTML
DL_RE = re.compile(r'href="(https?://download[^"]+mediafire\.com[^"]+)"', re.I)
ALT_RE = re.compile(r'kNO\s*=\s*"(https?://download[^"]+mediafire\.com[^"]+)"', re.I)


def resolve_mediafire(url: str, timeout: int = 20) -> str:
    r = requests.get(url, timeout=timeout, headers={
        "User-Agent": "Mozilla/5.0"
    })
    r.raise_for_status()
    html = r.text

    m = DL_RE.search(html)
    if m:
        return m.group(1)
    m = ALT_RE.search(html)
    if m:
        return m.group(1)

    # Fallback: look for 'Download file' button
    m = re.search(r'href="(https?://[^"]+)"[^>]*aria-label="Download file"', html, re.I)
    if m:
        return m.group(1)

    raise ValueError('Could not resolve MediaFire direct link')


def guess_filename_from_url(direct_url: str) -> str:
    # MediaFire direct URLs often end with /filename
    name = direct_url.split('?', 1)[0].rstrip('/').split('/')[-1]
    return name or 'mediafire.bin'


def head_filename(url: str, timeout: int = 20) -> str | None:
    try:
        r = requests.head(url, timeout=timeout, allow_redirects=True, headers={"User-Agent": "Mozilla/5.0"})
        cd = r.headers.get('Content-Disposition', '')
        m = re.search(r'filename\*=UTF-8\'\'([^;]+)', cd)
        if m:
            return requests.utils.unquote(m.group(1))
        m = re.search(r'filename="?([^";]+)"?', cd)
        if m:
            return m.group(1)
    except Exception:
        return None
    return None
