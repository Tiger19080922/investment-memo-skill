#!/usr/bin/env python3
"""Two plain diagrams for a memo.  Needs matplotlib.
  visuals.py chain INPUT.json OUT.png    root cause, from symptom down to cause
     {"rungs":[{"text":"Re-setting takes weeks","why":"An integrator must re-teach it","proof":"3 to 6 weeks","ref":"F12"}, ...], "ruled_out":[{"rung":2,"text":"Not cost: ..."}]}
     The last rung is the root and is drawn filled. "why" labels the arrow to the next rung.
  visuals.py steps INPUT.json OUT.png    one job, before and after, on the same time scale
     {"unit":"hours","before":[{"text":"Call integrator","time":40}],"after":[{"text":"Show the part","time":2}],"assumed":true}"""
import glob, json, os, sys, textwrap
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch
NAVY, BLUE, PALE, GREY, RED = "#0B1F3F", "#1F5FBF", "#EAF1FB", "#5B6472", "#C2410C"
lato = glob.glob(os.path.expanduser("~/Library/Fonts/Lato-*.ttf"))
for f in lato: fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Lato" if lato else "DejaVu Sans", "font.size": 11})


def wrap(t, n): return "\n".join(textwrap.wrap(t, n))


def chain(d, out):
    R = d["rungs"]; n = len(R); H = 1.18; fig, ax = plt.subplots(figsize=(6.6, n * H + .1)); ax.set_xlim(0, 6.6); ax.set_ylim(-n * H, .1); ax.axis("off")
    if n < 3: raise SystemExit("a chain needs three rungs or more; otherwise write a sentence")
    off = {o["rung"]: o["text"] for o in d.get("ruled_out", [])}
    for i, r in enumerate(R):
        if len(r["text"].split()) > 15: raise SystemExit(f"rung {i + 1} is over 15 words")
        root = i == n - 1; y = -i * H - .72
        ax.add_patch(FancyBboxPatch((.06, y), 3.75, .66, boxstyle="round,pad=.02,rounding_size=.06", fc=NAVY if root else PALE, ec=NAVY if root else BLUE, lw=1))
        ax.text(.2, y + .33, wrap(r["text"], 36 if root or i == 0 else 40), va="center", color="white" if root else NAVY, fontweight="bold" if root or i == 0 else "normal", fontsize=11, linespacing=1.15)
        t = " ".join(x for x in (r.get("proof", ""), f"[{r['ref']}]" if r.get("ref") else "") if x)
        side = [wrap(t, 36)] if t else []
        if i + 1 in off: side.append(wrap("Ruled out: " + off[i + 1], 36))
        ax.text(4.0, y + .33, "\n".join(side), va="center", color=GREY, fontsize=10, linespacing=1.2)
        if not root:
            ax.annotate("", xy=(.5, y - H + .72), xytext=(.5, y - .03), arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.4))
            ax.text(.68, y - .25, "Why? " + r.get("why", ""), va="center", color=BLUE, fontsize=10)
    fig.savefig(out, dpi=260, bbox_inches="tight", pad_inches=.06)


def steps(d, out):
    rows = [("Before", d["before"], GREY), ("After", d["after"], BLUE)]; top = max(sum(s["time"] for s in r[1]) for r in rows); n = sum(len(r[1]) for r in rows)
    fig, ax = plt.subplots(figsize=(6.6, .4 * n + 1.3)); y = 0; ticks = []
    for name, S, col in rows:
        x = 0; tot = sum(s["time"] for s in S); ax.text(-.36 * top * 1.25, y, f"{name}: {tot:g} {d['unit']}", fontweight="bold", color=NAVY, va="center", fontsize=12); y -= 1
        for s in S:
            ax.barh(y, s["time"], left=x, height=.6, color=col); ax.annotate(f"{s['time']:g}", (x + s["time"], y), xytext=(4, 0), textcoords="offset points", va="center", fontsize=10, color=NAVY)
            ax.text(-.02 * top, y, wrap(s["text"], 30), ha="right", va="center", fontsize=10, color=NAVY); x += s["time"]; y -= 1
        y -= .3
    ax.set_xlim(-.48 * top, top * 1.1); ax.set_ylim(y, .6); ax.axis("off")
    if d.get("assumed"): fig.text(.99, .01, "Times are estimates", ha="right", fontsize=10, color=RED)
    fig.savefig(out, dpi=260, bbox_inches="tight", pad_inches=.06)


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("chain", "steps"): sys.exit(__doc__)
    os.makedirs(os.path.dirname(os.path.abspath(sys.argv[3])), exist_ok=True); {"chain": chain, "steps": steps}[sys.argv[1]](json.load(open(sys.argv[2])), sys.argv[3]); print("wrote", sys.argv[3])
