#!/usr/bin/env python3
"""YouTube research for a memo. No API key.
  yt_research.py search OUT.json "query one" "query two" ...     list candidate videos, deduplicated across queries
  yt_research.py fetch OUT_DIR VIDEO_ID [VIDEO_ID ...]           save timestamped transcripts (one line per ~30 seconds)
Search results are candidates only: YouTube pads results with unrelated videos, so check title and channel before fetching.
Transcripts are usually auto-generated: names and numbers are often misheard. Check a figure against a second source."""
import html, json, os, re, subprocess, sys, time, urllib.parse, urllib.request

VENV = os.path.expanduser("~/.claude/skills/youtube-transcript/.venv/bin/python")  # used only if that skill is installed
UA = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.9"}


def text(x):
    if not x: return ""
    return x.get("simpleText") or "".join(r.get("text", "") for r in x.get("runs", []))


def walk(o):
    if isinstance(o, dict):
        if "videoRenderer" in o: yield o["videoRenderer"]
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)


def search(out, queries):
    found, failed = {}, []
    for q in queries:
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q)
        try:
            page = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25).read().decode("utf-8", "replace")
            m = re.search(r"ytInitialData\s*=\s*(\{.*?\});</script>", page, re.S)
            if not m: raise ValueError("no result data in the page (consent wall or layout change)")
            for v in walk(json.loads(m.group(1))):
                r = found.setdefault(v["videoId"], {
                    "id": v["videoId"], "url": "https://www.youtube.com/watch?v=" + v["videoId"], "title": text(v.get("title")),
                    "channel": text(v.get("ownerText")), "published": text(v.get("publishedTimeText")),
                    "length": text(v.get("lengthText")), "views": text(v.get("viewCountText")), "queries": []})
                if q not in r["queries"]: r["queries"].append(q)
        except Exception as e:
            failed.append({"query": q, "error": str(e)[:200]})
        time.sleep(1)
    rows = sorted(found.values(), key=lambda r: -len(r["queries"]))
    json.dump({"queries": queries, "failed": failed, "videos": rows}, open(out, "w"), indent=1, ensure_ascii=False)
    for r in rows: print(f'{r["id"]} | {r["length"]:>8} | {r["published"]:<14} | {r["channel"][:28]:<28} | {r["title"][:90]}')
    print(f"{len(rows)} videos, {len(failed)} failed queries -> {out}")
    for f in failed: print("FAILED:", f["query"], "-", f["error"])
    return 1 if failed and not rows else 0


FETCH = r'''
import sys
from youtube_transcript_api import YouTubeTranscriptApi
api = YouTubeTranscriptApi()
try: t = api.fetch(sys.argv[1], languages=["en", "en-IN", "hi"])
except Exception: t = next(iter(api.list(sys.argv[1]))).fetch()
print("LANG", getattr(t, "language_code", "?"), "AUTO" if getattr(t, "is_generated", None) else "MANUAL")
start, buf = None, []
for s in t.snippets:
    if start is None: start = s.start
    buf.append(s.text.replace("\n", " "))
    if s.start + s.duration - start >= 30:
        print("[%02d:%02d] %s" % (int(start)//60, int(start)%60, " ".join(buf))); start, buf = None, []
if buf: print("[%02d:%02d] %s" % (int(start)//60, int(start)%60, " ".join(buf)))
'''


def fetch(outdir, ids):
    has = lambda py: subprocess.run([py, "-I", "-c", "import youtube_transcript_api"], capture_output=True).returncode == 0
    python = next((py for py in (sys.executable, VENV) if os.path.exists(py) and has(py)), None)
    if not python:
        sys.exit("youtube-transcript-api is not installed. Install it with: python3 -m pip install youtube-transcript-api\n"
                 "Or read the transcript from the video page with page_transcript.js (see research-tracks.md, Video).")
    os.makedirs(outdir, exist_ok=True); bad = 0
    for v in ids:
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", v): print("SKIPPED, not a video id:", v); bad += 1; continue
        try: p = subprocess.run([python, "-I", "-c", FETCH, v], capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired: print(f"{v}: NO TRANSCRIPT (timed out)"); bad += 1; continue
        if p.returncode:
            err = [l for l in p.stderr.splitlines() if l.strip()]
            if "IpBlocked" in p.stderr or "RequestBlocked" in p.stderr:
                left = ids[ids.index(v):]
                print("BLOCKED: YouTube is refusing scripted requests from this connection. Stopped, because retrying makes it last longer.")
                print("Read these through the video page instead (page_transcript.js, see research-tracks.md, Video):", " ".join(left))
                return 3
            print(f"{v}: NO TRANSCRIPT ({(err[-1] if err else 'unknown error')[:160]})"); bad += 1; continue
        path = os.path.join(outdir, v + ".txt")
        open(path, "w").write(f"https://www.youtube.com/watch?v={v}\n" + html.unescape(p.stdout))
        print(f"{v}: {len(p.stdout.split())} words, {p.stdout.splitlines()[0]} -> {path}")
    return 1 if bad == len(ids) else 0


if __name__ == "__main__":
    if len(sys.argv) < 4 or sys.argv[1] not in ("search", "fetch"): sys.exit(__doc__)
    sys.exit((search if sys.argv[1] == "search" else fetch)(sys.argv[2], sys.argv[3:]))
