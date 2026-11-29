#!/usr/bin/env python3
"""Instagram publisher for @stacksimplified.samkr — official Instagram Graph API (graph.facebook.com), system-user token,
with GitHub (public repo ig-media, release "media") as the public file host that Instagram downloads from.
Reads IG_ACCESS_TOKEN, IG_USER_ID, GITHUB_TOKEN, GITHUB_REPO from <workspace>/.env — values are never printed.
Posts live in content/queue/<YYYY-MM-DD>_<HHMM>_<type>_<slug>/post.md (front matter + "## Caption", "## Hashtags",
"## Pinned comment" sections — content/CONTENT-OS.md). type: reel (media: path to mp4, cover: png/jpg) or
carousel (slide_01.jpg … slide_NN.jpg in the folder).

  python3 skills/scripts/ig_publish.py check                 account + publishing quota + GitHub host
  python3 skills/scripts/ig_publish.py stats                 live posts / followers / following -> brand-kit/profile.json (follow card)
  python3 skills/scripts/ig_publish.py prepare <folder>      DRY RUN: host the files, build the Instagram container, wait until Meta has
                                                             processed it, stop BEFORE publishing (nothing appears on the account;
                                                             unpublished containers expire after 24 h)
  python3 skills/scripts/ig_publish.py publish <folder>      publish NOW — refuses unless post.md says  approved_by_user: yes
  python3 skills/scripts/ig_publish.py due                   for a timer: prepares approved posts ~60 min before their slot (from the
                                                             folder name, IST) and publishes them at the slot (never early, max 2 h late)
Notes: Meta cuts direct resumable uploads that take > ~50 s, so with a slow connection reels go via the GitHub host (default when
GITHUB_TOKEN is set; --direct forces the old resumable route). The Instagram API only accepts JPEG images."""
import os, sys, re, json, time, shutil, argparse, glob, datetime as dt
import requests

def _root():
    d = os.path.dirname(os.path.abspath(__file__))
    while d != "/" and not os.path.isdir(f"{d}/content"): d = os.path.dirname(d)
    return d
W = _root()
CLOUD = bool(os.environ.get("IG_CLOUD"))
API = "https://graph.facebook.com/v24.0"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
QUEUE, POSTED = f"{W}/content/queue", f"{W}/content/posted"

def _env():
    e = {k: os.environ[k] for k in ("IG_ACCESS_TOKEN", "IG_USER_ID", "GITHUB_TOKEN", "GITHUB_REPO") if os.environ.get(k)}
    if CLOUD or not os.path.exists(f"{W}/.env"):
        if not e.get("IG_ACCESS_TOKEN"): sys.exit("IG_ACCESS_TOKEN missing")
        return e
    for l in open(f"{W}/.env"):
        if "=" in l and not l.lstrip().startswith("#"):
            k, v = l.rstrip("\n").split("=", 1); e[k.strip()] = v.strip()
    if not e.get("IG_ACCESS_TOKEN") or not e.get("IG_USER_ID"): sys.exit("IG_ACCESS_TOKEN / IG_USER_ID missing in .env")
    return e
ENV = _env()
TOKEN, USER = ENV["IG_ACCESS_TOKEN"], ENV["IG_USER_ID"]
HDR = {"Authorization": f"OAuth {TOKEN}"}          # tokens go in headers, never in URLs / logs
GH_REPO = ENV.get("GITHUB_REPO", "")
GH = {"Authorization": f"Bearer {ENV.get('GITHUB_TOKEN', '')}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}

def _chk(r):
    try: j = r.json()
    except ValueError: j = {"raw": r.text[:300]}
    if r.status_code >= 400 or (isinstance(j, dict) and "error" in j):
        err = j.get("error", j) if isinstance(j, dict) else j
        if isinstance(err, dict):
            det = " · ".join(f"{k}={err[k]}" for k in ("code", "error_subcode", "error_user_title", "error_user_msg", "fbtrace_id") if err.get(k))
            sys.exit(f"API error {r.status_code}: {err.get('message', err)}" + (f" [{det}]" if det else ""))
        sys.exit(f"API error {r.status_code}: {err}")
    return j
def get(path, **q): return _chk(requests.get(f"{API}/{path}", params=q, headers=HDR, timeout=60))
def post(path, **d): return _chk(requests.post(f"{API}/{path}", data=d, headers=HDR, timeout=120))

# ------------------------------------------------------------------ GitHub host (release "media" in GITHUB_REPO)
def _gh_release():
    r = requests.get(f"https://api.github.com/repos/{GH_REPO}/releases/tags/media", headers=GH, timeout=60)
    if r.status_code == 404:
        r = requests.post(f"https://api.github.com/repos/{GH_REPO}/releases", headers=GH, timeout=60,
                          json={"tag_name": "media", "name": "media", "body": "Instagram media host for scheduled posts (files are removed after posting)."})
    return _chk(r)
def gh_upload(path, name):
    """upload a local file as a release asset (replacing one with the same name); returns its public https URL."""
    if not GH_REPO: sys.exit("GITHUB_REPO missing in .env")
    rel = _gh_release()
    for a in rel.get("assets", []):
        if a["name"] == name: requests.delete(a["url"], headers=GH, timeout=60)
    ctype = "video/mp4" if name.endswith(".mp4") else "image/jpeg"
    size = os.path.getsize(path); t0 = time.time()
    with open(path, "rb") as f:
        r = requests.post(f"https://uploads.github.com/repos/{GH_REPO}/releases/{rel['id']}/assets", params={"name": name},
                          headers={**GH, "Content-Type": ctype, "Content-Length": str(size)}, data=f, timeout=3600)
    j = _chk(r); print(f"  hosted {name} ({size / 1e6:.1f} MB, {time.time() - t0:.0f} s)", flush=True)
    return j["browser_download_url"]
def gh_cleanup(prefix):
    rel = _gh_release()
    for a in rel.get("assets", []):
        if a["name"].startswith(prefix): requests.delete(a["url"], headers=GH, timeout=60)

# ------------------------------------------------------------------ post.md
def load(folder):
    folder = folder.rstrip("/"); folder = folder if os.path.isabs(folder) else (f"{W}/{folder}" if os.path.exists(f"{W}/{folder}") else f"{QUEUE}/{folder}")
    txt = open(f"{folder}/post.md").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", txt, re.S)
    fm = dict((k.strip(), v.strip()) for k, v in (l.split(":", 1) for l in m.group(1).splitlines() if ":" in l))
    sec = dict((h.strip(), b.strip()) for h, b in re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", m.group(2), re.S | re.M))
    return folder, fm, sec
def set_fm(folder, **kv):
    p = f"{folder}/post.md"; txt = open(p).read(); head, rest = txt.split("\n---\n", 1)
    for k, v in kv.items():
        if re.search(rf"(?m)^{k}:", head): head = re.sub(rf"(?m)^{k}:.*$", f"{k}: {v}", head)
        else: head += f"\n{k}: {v}"
    open(p, "w").write(head + "\n---\n" + rest)
def caption(sec):
    cap = sec.get("Caption", "").strip(); tags = sec.get("Hashtags", "").strip()
    if not cap or cap.startswith("TODO"): sys.exit("caption is TODO — package the post first")
    if tags and not tags.startswith("TODO") and tags not in cap: cap += "\n\n" + tags
    if len(cap) > 2200: sys.exit(f"caption too long ({len(cap)} > 2200)")
    if cap.count("#") > 30: sys.exit("more than 30 hashtags")
    return cap
def slot(folder):
    m = re.match(r"(\d{4}-\d{2}-\d{2})_(\d{2})(\d{2})_", os.path.basename(folder))
    return dt.datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}:{m.group(3)}:00").replace(tzinfo=IST) if m else None
def tag(folder): return os.path.basename(folder)[:40]

# ------------------------------------------------------------------ containers
def wait_ready(cid, limit=1200, every=8):
    t0 = time.time(); last = None
    while True:
        s = get(cid, fields="status_code,status"); code = s.get("status_code")
        if code != last: print(f"  {cid}: {code}", flush=True); last = code
        if code == "FINISHED": return
        if code in ("ERROR", "EXPIRED"): sys.exit(f"container {code}: {s.get('status')}")
        if time.time() - t0 > limit: sys.exit("timed out waiting for Meta to process the media")
        time.sleep(every)

def _reel(folder, fm, cap, direct=False, cover_url=None, thumb_offset=None, video_url=None):
    media = f"{W}/{fm['media']}"   # local file — only read for a direct upload / hosting from the Mac (the cloud uses video_url)
    d = dict(media_type="REELS", caption=cap, share_to_feed="true")
    cover_url = cover_url or fm.get("cover_url"); video_url = video_url or fm.get("video_url")
    if cover_url: d["cover_url"] = cover_url
    elif fm.get("cover") and not fm["cover"].startswith("TODO") and GH_REPO and not direct:
        from PIL import Image
        cj = f"{folder}/_cover.jpg"; Image.open(f"{W}/{fm['cover']}").convert("RGB").save(cj, quality=92)
        d["cover_url"] = gh_upload(cj, f"{tag(folder)}_cover.jpg")
    elif thumb_offset is not None: d["thumb_offset"] = str(int(thumb_offset))
    if not video_url and GH_REPO and not direct: video_url = gh_upload(media, f"{tag(folder)}.mp4")
    if video_url:
        cid = post(f"{USER}/media", video_url=video_url, **d)["id"]; print(f"container {cid}: Instagram is fetching the video")
        return cid
    size = os.path.getsize(media)
    c = post(f"{USER}/media", upload_type="resumable", **d); cid, uri = c["id"], c["uri"]
    print(f"container {cid}: direct upload {size / 1e6:.1f} MB …", flush=True); t0 = time.time()
    with open(media, "rb") as f:
        r = requests.post(uri, data=f, headers={**HDR, "offset": "0", "file_size": str(size)}, timeout=1800)
    if r.status_code >= 400:
        sys.exit(f"direct upload rejected after {time.time() - t0:.0f} s (Meta cuts uploads > ~50 s) — drop --direct to use the GitHub host")
    return cid

def _carousel(folder, cap, fm=None):
    urls = [u.strip() for u in (fm or {}).get("slide_urls", "").split(",") if u.strip()]
    if not urls:
        slides = sorted(glob.glob(f"{folder}/slide_*.jpg"))
        if not 2 <= len(slides) <= 10: sys.exit(f"carousel needs 2–10 slide_*.jpg files (found {len(slides)})")
        urls = [gh_upload(p, f"{tag(folder)}_{os.path.basename(p)}") for p in slides]
    kids = []
    for url in urls:
        kids.append(post(f"{USER}/media", image_url=url, is_carousel_item="true")["id"])
    for k in kids: wait_ready(k, every=3)
    cid = post(f"{USER}/media", media_type="CAROUSEL", children=",".join(kids), caption=cap)["id"]
    print(f"carousel container {cid} with {len(kids)} slides"); return cid

def prepare(folder, direct=False, **kw):
    folder, fm, sec = load(folder); cap = caption(sec); typ = fm.get("type")
    if typ == "reel": cid = _reel(folder, fm, cap, direct=direct, **kw)
    elif typ == "carousel": cid = _carousel(folder, cap, fm)
    else: sys.exit(f"type '{typ}' not supported (reel / carousel)")
    wait_ready(cid)
    set_fm(folder, container_id=cid, container_ready_at=dt.datetime.now(IST).isoformat(timespec="minutes"))
    print(f"READY — NOT published. container {cid} (expires ~24 h after it was built)")
    return cid

def publish(folder, **kw):
    folder, fm, sec = load(folder)
    if fm.get("approved_by_user", "no").lower() != "yes": sys.exit("REFUSED: post.md does not say approved_by_user: yes")
    if fm.get("status") == "posted": sys.exit("already posted")
    cid = fm.get("container_id"); fresh = False
    if cid and fm.get("container_ready_at"):
        age = dt.datetime.now(IST) - dt.datetime.fromisoformat(fm["container_ready_at"])
        fresh = age < dt.timedelta(hours=22) and get(cid, fields="status_code").get("status_code") == "FINISHED"
    if not fresh: cid = prepare(folder, **kw)
    for attempt in range(3):                                     # Meta sometimes answers media_publish with a transient "Fatal / internal error"
        try: mid = post(f"{USER}/media_publish", creation_id=cid)["id"]; break
        except SystemExit as e:
            print(f"  publish attempt {attempt + 1} failed: {e}", flush=True)
            if attempt == 2:
                set_fm(folder, container_id="", container_ready_at="")   # drop this container: the next run builds a fresh one
                raise
            time.sleep(20)
    link = get(mid, fields="permalink").get("permalink", "")
    print(f"PUBLISHED {mid} {link}")
    pin = sec.get("Pinned comment", "").strip()
    if pin and not pin.startswith("TODO"):
        try: post(f"{mid}/comments", message=pin); print("comment posted (pin it in the app)")
        except SystemExit as e: print(f"comment not posted: {e}")
    if GH_REPO:
        try: gh_cleanup(tag(folder))
        except SystemExit: pass
    set_fm(folder, status="posted", media_id=mid, permalink=link, posted_at=dt.datetime.now(IST).isoformat(timespec="minutes"))
    os.makedirs(POSTED, exist_ok=True); shutil.move(folder, f"{POSTED}/{os.path.basename(folder)}")
    return mid

def due():
    if CLOUD: return _due()
    lock = f"{W}/content/.publish.lock"
    if os.path.exists(lock) and time.time() - os.path.getmtime(lock) < 45 * 60:
        print("another run is still working — skipping"); return
    open(lock, "w").write(str(os.getpid()))
    try: _due()
    finally:
        try: os.remove(lock)
        except OSError: pass

def _due():
    now = dt.datetime.now(IST)
    print(f"[{now:%Y-%m-%d %H:%M} IST] checking queue", flush=True)
    failed = []
    for name in sorted(os.listdir(QUEUE)):
        folder = f"{QUEUE}/{name}"
        if not os.path.exists(f"{folder}/post.md"): continue
        _, fm, _ = load(folder); t = slot(folder)
        if fm.get("type") not in ("reel", "carousel") or fm.get("approved_by_user", "no").lower() != "yes" or fm.get("status") == "posted" or not t: continue
        if fm.get("cloud") == "yes" and not CLOUD: continue          # handed to the GitHub cloud runner — never publish it from the Mac too
        try:                                                          # one broken post must never block the others
            if t - dt.timedelta(minutes=60) <= now < t and not fm.get("container_id"): print(f"[{name}] preparing ahead of {t:%H:%M}"); prepare(folder)
            elif t <= now < t + dt.timedelta(hours=12): print(f"[{name}] slot {t:%a %H:%M} reached — publishing"); publish(folder)
        except (Exception, SystemExit) as e:
            print(f"[{name}] FAILED: {e}", flush=True); failed.append(name)
    if failed: print(f"::warning::failed this run (will retry next run): {', '.join(failed)}", flush=True)   # never exit non-zero: the workflow must still save the status of posts that DID publish


# ------------------------------------------------------------------ cloud queue (GitHub repo is the source of truth for approved posts)
def _gh_put(path, data_bytes, msg):
    import base64
    url = f"https://api.github.com/repos/{GH_REPO}/contents/{path}"
    cur = requests.get(url, headers=GH, timeout=60); sha = cur.json().get("sha") if cur.ok else None
    body = {"message": msg, "content": base64.b64encode(data_bytes).decode(), **({"sha": sha} if sha else {})}
    return _chk(requests.put(url, headers=GH, json=body, timeout=120))
def push(folder):
    """host the post's media on the GitHub release, write the public URLs into post.md, upload post.md to the repo queue."""
    folder, fm, sec = load(folder); caption(sec)
    if fm.get("approved_by_user", "no").lower() != "yes": sys.exit("REFUSED: only approved posts go to the cloud queue")
    if fm.get("type") == "reel":
        if not fm.get("video_url"): set_fm(folder, video_url=gh_upload(f"{W}/{fm['media']}", f"{tag(folder)}.mp4"))
        if fm.get("cover") and not fm.get("cover_url"):
            from PIL import Image
            cj = f"{folder}/_cover.jpg"; Image.open(f"{W}/{fm['cover']}").convert("RGB").save(cj, quality=92)
            set_fm(folder, cover_url=gh_upload(cj, f"{tag(folder)}_cover.jpg"))
    elif fm.get("type") == "carousel" and not fm.get("slide_urls"):
        urls = [gh_upload(p, f"{tag(folder)}_{os.path.basename(p)}") for p in sorted(glob.glob(f"{folder}/slide_*.jpg"))]
        set_fm(folder, slide_urls=",".join(urls))
    set_fm(folder, cloud="yes")
    _gh_put(f"content/queue/{os.path.basename(folder)}/post.md", open(f"{folder}/post.md", "rb").read(), f"queue {os.path.basename(folder)}")
    print(f"pushed {os.path.basename(folder)} to the cloud queue")
def sync():
    """pull statuses back from the cloud: posts the cloud has published are moved to content/posted locally."""
    for sub in ("posted",):
        r = requests.get(f"https://api.github.com/repos/{GH_REPO}/contents/content/{sub}", headers=GH, timeout=60)
        if not r.ok: continue
        for it in r.json():
            name = it["name"]; loc = f"{QUEUE}/{name}"
            if os.path.isdir(loc):
                md = requests.get(f"https://raw.githubusercontent.com/{GH_REPO}/main/content/{sub}/{name}/post.md", timeout=60).text
                open(f"{loc}/post.md", "w").write(md); os.makedirs(POSTED, exist_ok=True); shutil.move(loc, f"{POSTED}/{name}")
                print(f"synced: {name} was published by the cloud")

def stats(write=True):
    s = get(USER, fields="username,followers_count,follows_count,media_count")
    print(f"@{s['username']}: {s['media_count']} posts · {s['followers_count']} followers · {s['follows_count']} following")
    if write:
        p = f"{W}/brand-kit/profile.json"; d = json.load(open(p))
        d.update(posts=s["media_count"], followers=s["followers_count"], following=s["follows_count"], updated=dt.date.today().isoformat())
        json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
    return s

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["check", "stats", "prepare", "publish", "due", "push", "sync"]); ap.add_argument("folder", nargs="?")
    ap.add_argument("--cover-url"); ap.add_argument("--thumb-offset", type=int); ap.add_argument("--video-url"); ap.add_argument("--direct", action="store_true")
    a = ap.parse_args()
    if a.cmd == "check":
        stats(write=False); q = get(f"{USER}/content_publishing_limit", fields="config,quota_usage")["data"][0]
        print(f"publishing quota: {q['quota_usage']} / {q['config']['quota_total']} in the last 24 h")
        if GH_REPO:
            r = requests.get(f"https://api.github.com/repos/{GH_REPO}", headers=GH, timeout=30).json()
            print(f"GitHub host: {GH_REPO} · public: {not r.get('private')} · can upload: {(r.get('permissions') or {}).get('push')}")
    elif a.cmd == "stats": stats()
    elif a.cmd == "due": due()
    elif a.cmd == "sync": sync()
    elif a.cmd == "push":
        if not a.folder: sys.exit("folder required")
        push(a.folder)
    else:
        if not a.folder: sys.exit("folder required")
        if a.cmd == "prepare":
            kw = dict(cover_url=a.cover_url, thumb_offset=a.thumb_offset, video_url=a.video_url) if True else {}
            folder, fm, _ = load(a.folder)
            prepare(a.folder, direct=a.direct, **(kw if fm.get("type") == "reel" else {}))
        else:
            folder, fm, _ = load(a.folder)
            publish(a.folder, direct=a.direct, **(dict(cover_url=a.cover_url, thumb_offset=a.thumb_offset, video_url=a.video_url) if fm.get("type") == "reel" else {}))
