#!/usr/bin/env python3
"""Save transcripts read by page_transcript.js.
  save_page_transcripts.py RESULT_FILE OUT_DIR
RESULT_FILE is a saved browser tool result (JSON list of text items) or plain text holding one or more transcripts.
Writes OUT_DIR/VIDEO_ID.txt for each complete transcript. Exit code 1 if any transcript failed or looks cut short."""
import json, os, re, sys


def seconds(s):
    n = 0
    for p in s.split(":"): n = n * 60 + int(p)
    return n


def blocks(raw):
    try: items = json.loads(raw)
    except ValueError: return [raw]
    if isinstance(items, str): return [items]
    if isinstance(items, dict): items = items.get("content", [items])
    return [i.get("text", "") if isinstance(i, dict) else str(i) for i in items]


def main(src, out):
    os.makedirs(out, exist_ok=True); bad = found = 0
    for b in blocks(open(src, encoding="utf-8").read()):
        q = b.find('"STATUS ')
        if q >= 0:  # the tool returns the page's string JSON-encoded
            try: b = json.JSONDecoder().raw_decode(b[q:])[0]
            except ValueError: print("FAILED: result is cut off, run this video again on its own"); found += 1; bad += 1; continue
        elif "STATUS " in b: b = b[b.find("STATUS "):]
        else: continue
        found += 1
        head = b.splitlines()[0]
        if not head.startswith("STATUS ok"): print("FAILED:", head); bad += 1; continue
        vid = re.search(r"watch\?v=([A-Za-z0-9_-]{11})", b).group(1)
        path = os.path.join(out, vid + ".txt")
        open(path, "w", encoding="utf-8").write(b.split("\n", 1)[1].rstrip() + "\n")
        last, total = re.search(r"last=(\S+) video_length=(\S+)", head).groups()
        note = ""
        if total != "unknown" and seconds(total) - seconds(last) > max(60, seconds(total) * 0.05):
            note = f"  CHECK: text stops at {last} of {total}"; bad += 1
        print(f"{vid}: {len(b.split())} words, to {last} of {total} -> {path}{note}")
    if not found: print("No transcript found in", src); return 1
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
