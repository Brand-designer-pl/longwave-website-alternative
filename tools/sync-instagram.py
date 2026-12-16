"""Build the homepage Instagram gallery. Keep credentials and CDN URLs out of dist."""
import hashlib
import html
import json
import os
import re
import shutil
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".instagram-cache"
ACCOUNT = "longwave_boards"
API = "https://graph.instagram.com/v25.0/"
START = '<div class="instagram-grid">'
END = '</div><dialog aria-label="Post'
COUNT = 8


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def get(url, token=None):
    headers = {"Authorization": "Bearer " + token} if token else {}
    with build_opener(NoRedirect).open(Request(url, headers=headers), timeout=15) as response:
        data = response.read(12_000_001)
        if len(data) > 12_000_000:
            raise ValueError("oversized response")
        return data


def image_name(data):
    if data.startswith(b"\xff\xd8\xff") and data.endswith(b"\xff\xd9"):
        ext = "jpg"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        ext = "webp"
    elif data.startswith(b"\x89PNG\r\n\x1a\n"):
        ext = "png"
    else:
        raise ValueError("invalid image")
    return hashlib.sha256(data).hexdigest()[:24] + "." + ext


def fetch(token, folder):
    user = json.loads(get(API + "me?fields=id,username", token))
    if user["username"].lower() != ACCOUNT or not str(user["id"]).isdigit():
        raise ValueError("wrong account")
    fields = "id,username,media_type,media_url,thumbnail_url,permalink,caption,timestamp"
    media = json.loads(get(API + str(user["id"]) + "/media?limit=25&fields=" + fields, token))
    posts = []
    for item in sorted(media["data"], key=lambda x: x["timestamp"], reverse=True):
        if item.get("username", "").lower() != ACCOUNT:
            continue
        if item["media_type"] not in ("VIDEO", "IMAGE", "CAROUSEL_ALBUM"):
            continue
        src = item["thumbnail_url" if item["media_type"] == "VIDEO" else "media_url"]
        url = urlsplit(src)
        if url.scheme != "https" or not (url.hostname or "").endswith((".cdninstagram.com", ".fbcdn.net")):
            raise ValueError("unexpected CDN")
        data = get(src)
        name = image_name(data)
        (folder / name).write_bytes(data)
        posts.append(dict(file=name, url=item["permalink"], caption=item.get("caption") or ""))
        if len(posts) == COUNT:
            break
    render(posts, folder)
    (folder / "posts.json").write_text(json.dumps(posts, ensure_ascii=False))


def render(posts, folder):
    if len(posts) != COUNT or len({p["url"] for p in posts}) != COUNT:
        raise ValueError("incomplete gallery")
    cards = []
    for post in posts:
        url, name = post["url"], post["file"]
        if not re.fullmatch(r"https://(?:www\.)?instagram\.com/(?:longwave_boards/)?(?:p|reel|tv)/[\w-]+/?", url):
            raise ValueError("invalid post URL")
        if not re.fullmatch(r"[a-f0-9]{24}\.(jpg|webp|png)", name) or image_name((folder/name).read_bytes()) != name:
            raise ValueError("invalid cache")
        caption = post["caption"].strip()
        title = caption.splitlines()[0][:100] if caption else "LONGWAVE na Instagramie"
        desc = html.escape(caption).replace("\n", "&#10;")
        cards.append(f'<a href="{url}" data-caption="{desc}"><img src="../assets/instagram/{name}" width="800" height="1000" alt="{html.escape(title)}" loading="lazy" decoding="async"><span class="instagram-caption"><span>{html.escape(title)}</span><small>Zobacz post</small></span></a>')
    return "".join(cards)


def main():
    token = os.environ.get("INSTAGRAM_ACCESS_TOKEN")
    if token:
        try:
            with tempfile.TemporaryDirectory(dir=ROOT) as temp:
                folder = Path(temp)
                fetch(token, folder)
                CACHE.mkdir(exist_ok=True)
                for image in folder.glob("*.*"):
                    if image.name != "posts.json":
                        image.replace(CACHE / image.name)
                (folder / "posts.json").replace(CACHE / "posts.json")
            print("Instagram API OK: 8 posts from @longwave_boards")
        except Exception as exc:
            print(f"::warning::Instagram API unavailable ({type(exc).__name__}, HTTP {getattr(exc,'code','-')}). Using previous gallery.")
    else:
        print("::warning::INSTAGRAM_ACCESS_TOKEN missing. Using previous gallery.")
    try:
        posts = json.loads((CACHE / "posts.json").read_text())
        cards = render(posts, CACHE)
    except (OSError, ValueError, TypeError, KeyError):
        print("Using bundled Instagram gallery")
        return
    page = ROOT / "dist/amigos/index.html"
    before, rest = page.read_text().split(START)
    _, after = rest.split(END)
    assets = ROOT / "dist/assets/instagram"
    for post in posts:
        shutil.copyfile(CACHE / post["file"], assets / post["file"])
    page.write_text(before + START + cards + END + after)
    for old in CACHE.iterdir():
        if old.name != "posts.json" and old.name not in {p["file"] for p in posts}:
            old.unlink()


if __name__ == "__main__":
    main()
