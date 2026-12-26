#!/usr/bin/env python3
"""Mechanical checks on a memo before anyone reads it.  check_memo.py MEMO.md LEDGER.jsonl [model/*.json model/*.md]
Checks form, not truth. Errors must be fixed; warnings must be looked at.
Ledger: one JSON object a line: id (F1...), claim, status, source, url, published, accessed, track, critical (true/false), rechecked (true/false), origin"""
import json, re, sys
if len(sys.argv) < 3: sys.exit(__doc__)
memo = open(sys.argv[1]).read(); err, warn, led = [], [], {}
STATUS = {"FACT", "REPORTED", "COMPANY", "CALL", "INFERENCE", "ASSUMPTION", "CONTRADICTED", "NOT FOUND"}
for n, line in enumerate(open(sys.argv[2]), 1):
    if not line.strip(): continue
    try: r = json.loads(line)
    except json.JSONDecodeError: err.append(f"ledger line {n}: not valid JSON"); continue
    i = r.get("id", "")
    if not re.fullmatch(r"F\d+", i): err.append(f"ledger line {n}: id must look like F12"); continue
    if i in led: err.append(f"{i}: used twice")
    led[i] = r; s = r.get("status")
    if s not in STATUS: err.append(f"{i}: unknown status {s!r}")
    if s in ("FACT", "REPORTED", "COMPANY") and not (r.get("url") or r.get("source", "").startswith("private:")): err.append(f"{i}: {s} with no link (or 'private: deck p.4')")
    if s in ("FACT", "REPORTED", "COMPANY") and not r.get("published"): warn.append(f"{i}: no publication date")
    if r.get("critical") and not r.get("rechecked"): err.append(f"{i}: decision-critical but never reopened")
cited = set(re.findall(r"\bF\d+\b", memo))
for i in sorted(cited - set(led), key=lambda x: int(x[1:])): err.append(f"{i}: cited in the memo, missing from the ledger")
for i, r in led.items():
    if i in cited and r.get("status") == "CONTRADICTED": warn.append(f"{i}: contradicted; the memo must say so where it is cited")
    if r.get("critical") and i not in cited: warn.append(f"{i}: decision-critical but not used in the memo")
NEED = {"summary": r"summary", "problem": r"problem", "market": r"how big|market", "solution": r"solution|the solve|how .+ solves|how it works", "product": r"product", "why now": r"why now|timing", "landscape": r"landscape|outside forces", "founders": r"founder|team", "traction": r"traction", "rivals": r"rival|compet",
        "business model": r"business model|unit economics|make money", "moat": r"moat", "valuation": r"worth|valuation|price", "returns": r"return", "risks": r"go wrong|risk", "diligence": r"diligence|check before", "sources": r"sources|resources"}
heads = " \n".join(re.findall(r"^##+ (.+)$", memo, re.M)).lower()
for k, p in NEED.items():
    if not re.search(p, heads): err.append(f"no section covers: {k}")
if not re.search(r"\bI (?:recommend|would)\b.{0,80}\b(invest|lead|pass|back|join|wait)", memo[:2500], re.I | re.S): err.append("no clear recommendation near the top")
for x in ("TODO", "TBD", "XX", "lorem"):
    if re.search(rf"\b{x}\b", memo): err.append(f"placeholder left in: {x}")
known = " ".join(json.dumps(r, ensure_ascii=False) for r in led.values()) + " ".join(open(p).read() for p in sys.argv[3:])
nums = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", known) if x.strip(",")]
main = re.split(r"^## Appendix", memo, flags=re.M)[0]; seen = set()
for m in re.finditer(r"(?:[$₹]|INR |Rs\.? ?)\d[\d,]*\.?\d*|\d[\d,]*\.?\d*\s?(?:%|x\b)", main):
    raw = m.group(0); v = float(re.search(r"\d[\d,]*\.?\d*", raw).group(0).replace(",", ""))
    if raw in seen: continue
    seen.add(raw)
    if not any(abs(k * f - v) <= max(.051, abs(v) * .012) for k in nums for f in ((1, 100) if "%" in raw else (1, .001, 1e-6, 1e-9))):
        warn.append(f"figure {raw} is in neither the ledger nor the model: ...{main[max(0, m.start()-45):m.end()+15]!r}")
def part(pat):
    """Text of every section whose heading matches, up to the next heading of the same or higher level."""
    out, lines, lvl = [], main.split("\n"), 0
    for l in lines:
        h = re.match(r"(#{2,}) (.+)", l)
        if h and lvl and len(h.group(1)) <= lvl: lvl = 0
        if h and not lvl and re.search(pat, h.group(2), re.I): lvl = len(h.group(1))
        elif lvl: out.append(l)
    return "\n".join(out)
SOFT = r"trust|accountability|brand|relationships?|team|execution|speed|first[- ]mover|expertise|data|technology|technical prowess|customer love"
for m in re.finditer(rf"[^.!?\n]*(?:\bmoat (?:is|comes from|lies in)|\bdefensib\w+ (?:is|comes from)|\bwins? (?:on|through|over|with))\s+(?:its |the |their |our |both )?(?:{SOFT})\b[^.!?\n]*", main, re.I):
    err.append(f"a virtue used as a moat or a reason to win; name the mechanism: {m.group(0).strip()[:110]!r}")
def bare(text):
    return [l for l in text.split("\n") if re.match(r"\s*(?:[-*]|\d+\.) ", l) and len(l.split()) < 14]
# working notes that leaked onto the page; diligence, sources and appendices are allowed to talk about gaps
page, keep = [], True
for l in main.split("\n"):
    if l.startswith("## "): keep = not re.search(r"diligence|check before|sources|resources|notes", l, re.I)
    if keep: page.append(l)
LEAK = {"the search, not the finding": r"\bI (?:have )?(?:found no|could(?: not|n't) find|did(?: not|n't) find|not found|searched|looked for|reopened|checked)\b|search (?:results|snippet)|\bsnippet\b",
        "a comment on your own evidence": r"\bI (?:treat|read) (?:it|this|these|them|the)\b|\bI use (?:it|them|these|the figures?)\b|(?:are|is) my example|with care\b",
        "an argument with an earlier draft": r"\b(?:comfortable|easy|earlier|previous) (?:argument|line|story|version|draft)\b|no longer support",
        "framework words": r"\broot cause\b|\bruled out\b|\brung\b|\bpain test\b|\bentry test\b|\bledger\b|\bstatus quo test\b"}
for why, p in LEAK.items():
    for l in page:
        for m in re.finditer(p, l, re.I): err.append(f"working note on the page ({why}): ...{l[max(0, m.start()-40):m.end()+40]!r}")
q = [m for l in page for m in re.findall(r"^\*\*[^*]+\?\*\*", l)]
if len(q) > 1: err.append(f"{len(q)} paragraphs open with a bold question, e.g. {q[0]}; state the finding instead")
for l in page:
    for m in re.finditer(r"\b(?:is|are) not (?:the |this |a )?[\w -]{2,30}\. (?:It|This|They) (?:is|are)\b", l): warn.append(f"'not X. It is Y' phrasing: {m.group(0)!r}")
sol = part(r"solution|the solve|how .+ solves|how it works")
COVER = {"who pays for it": r"\bbudget|\bpays?\b|\bbuyer|\bhead of|\bmanager|\bCEO|\bCFO", "how often it happens": r"\b(?:\d[\d,]*|once|twice|two|three|four|five|six|ten|dozens|hundreds|thousands)\b(?: \w+){0,3} (?:a|per|each|every) (?:day|week|month|quarter|year|shift|hour)\b|\bevery (?:\w+ )?(?:day|week|month|shift|hour)s?\b|\bdaily\b|\bweekly\b|\bmonthly\b",
         "what it costs": r"[$₹€]\s?\d", "what they do today": r"\btoday\b|\bcurrently\b|\bworkaround|\bat present"}
if (p0 := part(r"problem")):
    miss = [k for k, p in COVER.items() if not re.search(p, p0, re.I)]
    if miss: err.append("the problem section does not say: " + "; ".join(miss))
    if len(p0.split()) < 500: warn.append(f"the problem section is only {len(p0.split())} words")
if sol:
    if len(sol.split()) < 400: warn.append(f"the solution section is only {len(sol.split())} words")
    if not re.search(r"\d", sol): err.append("the solution section has no number, so before and after cannot be compared")
# statements that would fit any startup
GENERIC = r"[^.!?\n|]*(?:\bcompetitors? (?:may|might|could|can) (?:take|copy|catch|enter|emerge|win)|\b(?:product|technology) (?:may|might|could) (?:not work|fail)|\bexecution risk|\bkey[- ]person|\bmarket (?:may|might|could) not|\b(?:economic|macro)\w* (?:downturn|risk|slowdown)|\bregulatory (?:uncertainty|risk)\b|\bfail to (?:scale|execute|hire))[^.!?\n|]*"
for m in re.finditer(GENERIC, part(r"go wrong|risk"), re.I): err.append(f"a risk that fits any startup; give the mechanism and the number, or cut it: {m.group(0).strip()[:100]!r}")
wn = part(r"why now|timing")
if wn and not re.search(r"\b(?:19|20)\d\d\b", wn) and not re.search(r"\bnot yet\b|\bunclear\b|\btiming is not\b|\bnot about timing\b|\bat any time\b", wn, re.I): err.append("why now has no date and no plain verdict such as 'not yet' or 'timing is not the point'")
for m in re.finditer(r"[^.!?\n]*\b(?:market is (?:growing|booming|exploding)|AI is (?:booming|everywhere|exploding)|growing (?:interest|demand|adoption))\b[^.!?\n]*", wn, re.I): warn.append(f"a trend is not a change; what became possible, and when? {m.group(0).strip()[:90]!r}")
for m in re.finditer(r"[^.!?\n]*\bno (?:direct |real |true )?(?:competit(?:ors?|ion)|rivals?)\b[^.!?\n]*", part(r"rival|compet"), re.I): warn.append(f"'no rival' needs its reason and what customers do today: {m.group(0).strip()[:90]!r}")
riv, prob, team = part(r"rival|compet"), part(r"problem"), part(r"team")
if len(bare(riv)) >= 3: err.append(f"rivals read as a list ({len(bare(riv))} short bullets); say how each competes and who wins which deal")
if riv and not re.search(r"\bloses?\b|\blost\b|beats? (?:it|them)|better than", riv, re.I): warn.append("the rivals section never says where this company loses")
if riv and not re.search(r"\btoday\b|\bcurrently\b|in-house|does nothing|do nothing|by hand|manual|spreadsheet|\bhabit", riv, re.I): err.append("the competition section never says what customers do today")
if prob and len(re.findall(r"\bbecause\b|\bwhy\b|\bso that\b|\bcauses?\b", prob, re.I)) < 4: warn.append("the problem section hardly explains causes; it may list symptoms")
if len(bare(team)) >= 3: warn.append("the team section reads as a list")
if not re.search(r"walk[- ]away|would not pay|stop at|above \$?[\d.]+", main, re.I): err.append("no walk-away price")
if len(re.findall(r"^!\[", main, re.M)) < 2: warn.append("fewer than two pictures; the problem and the solution should each have one")
sents = [s for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\[[^\]]*\]|[*_|#>]", " ", re.sub(r"^\|.*$|^:::.*$", ".", main, flags=re.M))) if len(s.split()) > 3]
long = [s for s in sents if len(s.split()) > 35]
if long: warn.append(f"{len(long)} sentences over 35 words, e.g. {' '.join(long[0].split()[:14])}...")
c = {}
for i in cited & set(led): c[led[i]["status"]] = c.get(led[i]["status"], 0) + 1
print(f"{len(main.split())} words in the main memo, {len(led)} ledger rows, {len(cited)} cited. Cited by status: {c}")
for e in err: print("ERROR  ", e)
for w in warn: print("WARNING", w)
print(f"{len(err)} errors, {len(warn)} warnings"); sys.exit(1 if err else 0)
