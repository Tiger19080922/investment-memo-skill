#!/usr/bin/env python3
"""Market size and return sums for a memo, so no number is worked out by hand. Needs matplotlib.
  model.py market  INPUT.json OUT_DIR
  model.py returns INPUT.json OUT_DIR
  model.py valuation INPUT.json OUT_DIR
market:  {"title","unit","inputs":{"agents":{"low":1,"base":2,"high":3,"status":"FACT|REPORTED|ASSUMPTION","source":"...","label":"name shown in tables (optional)"}},
          "steps":[["minutes","agents*minutes_each"],["market","minutes*price/1e9"]],"result":"market"}
returns: {"company","fund_size","cheque","pre_money","round_size"(optional, default = cheque),"entry_year","exit_year",
          "arr_now"(optional),"later_dilution":[0.15,0.15,0.15],
          "scenarios":[{"name","revenue","multiple","probability","later_dilution"(optional)}]}   money in $M
valuation: worked case in assets/valuation_example.json. Money in $M.
  round_size, prices [pre-money levels to compare], target_moic (probability-weighted), later_dilution, scenarios (as in returns, probability needed)
  metric (optional, default "ARR"): name of the yearly figure in arr, such as "revenue" when sales are one-time; ask_is_mine true when ask_pre is the author's own proposal
  sold_share [low,high] share usually sold in such a round; arr (cleaned, optional)
  comps [{name,date "YYYY-MM",round,source, pre_money or round_size, arr(optional), arr_note}]  only round_size = price is implied from sold_share
  comp_adjust [{reason,pct}] e.g. -25; next_round {arr [low,base,high], multiple [low,base,high], step_up [low,base,high], months}
  fund {size,target_ownership,max_share,reserve_ratio}; burn {monthly,months_to_milestone} (optional)"""
import ast, json, operator as op, os, sys, textwrap
OPS = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv, ast.Pow: op.pow, ast.USub: op.neg}


def num(x): return f"{x:,.0f}" if abs(x) >= 1000 else f"{x:,.4g}"


def usd(x, spec=",.0f"):
    s = format(abs(x), spec); return ("-" if x < 0 and float(s.replace(",", "")) else "") + f"${s}M"


def calc(expr, env):
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
        if isinstance(n, ast.Name):
            if n.id not in env: raise SystemExit(f"'{n.id}' in '{expr}' is not an input or an earlier step")
            return env[n.id]
        if isinstance(n, ast.BinOp) and type(n.op) in OPS: return OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS: return OPS[type(n.op)](ev(n.operand))
        raise SystemExit(f"Only + - * / ** are allowed: {expr}")
    return ev(ast.parse(expr, mode="eval"))


def plot():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    import glob; from matplotlib import font_manager as fm
    lato = glob.glob(os.path.expanduser("~/Library/Fonts/Lato-*.ttf"))
    for f in lato: fm.fontManager.addfont(f)
    plt.rcParams.update({"font.family": "Lato" if lato else "DejaVu Sans", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    return plt


def market(d, out):
    inp = d["inputs"]
    for k, v in inp.items():
        if v.get("status") not in ("FACT", "REPORTED", "ASSUMPTION"): raise SystemExit(f"input '{k}' needs status FACT, REPORTED or ASSUMPTION")
        if v["status"] != "ASSUMPTION" and not v.get("source"): raise SystemExit(f"input '{k}' is {v['status']} but has no source")
        v.setdefault("low", v["base"]); v.setdefault("high", v["base"])

    show = lambda k: inp[k].get("label", k.replace("_", " "))

    def run(pick):
        env = {k: v[pick.get(k, "base")] for k, v in inp.items()}
        for name, e in d["steps"]: env[name] = calc(e, env)
        return env
    base = run({}); r = d["result"]; u = d.get("unit", "")
    swing = sorted(((k, run({k: "low"})[r], run({k: "high"})[r]) for k, v in inp.items() if v["low"] != v["high"]), key=lambda x: -abs(x[2] - x[1]))
    L = [f"### {d['title']}", "", "| Input | Low | Base | High | Status | Source |", "|---|---|---|---|---|---|"]
    L += [f"| {show(k)} | {v['low']:,} | {v['base']:,} | {v['high']:,} | {v['status']} | {v.get('source', 'my assumption')} |" for k, v in inp.items()]
    L += ["", "| Step | Formula | Base |", "|---|---|---|"] + [f"| {n} | {e.replace('**', ' ^ ').replace('*', ' x ')} | {num(base[n])} |" for n, e in d["steps"]]
    L += ["", f"**Result: {num(base[r])} {u}**", ""]
    if swing:
        L += ["| Change one input at a time | At low | At high |", "|---|---|---|"] + [f"| {show(k)} | {num(a)} | {num(b)} |" for k, a, b in swing]
        L += ["", f"The input that moves the answer most is **{show(swing[0][0])}**."]
        plt = plot(); fig, ax = plt.subplots(figsize=(6.6, 0.55 * len(swing) + 1.3))
        for i, (k, a, b) in enumerate(reversed(swing)):
            ax.barh(i, b - a, left=a, color="#1F5FBF", height=.5)
            ax.annotate(f"{min(a,b):,.3g}", (min(a, b), i), xytext=(-4, 0), textcoords="offset points", ha="right", va="center")
            ax.annotate(f"{max(a,b):,.3g}", (max(a, b), i), xytext=(4, 0), textcoords="offset points", va="center")
        ax.axvline(base[r], color="#0B1F3F", lw=1); ax.set_yticks(range(len(swing))); ax.set_yticklabels([show(k) for k, _, _ in reversed(swing)])
        ax.set_xlabel(u); ax.use_sticky_edges = False; ax.margins(x=.18); fig.tight_layout(); fig.savefig(os.path.join(out, "market_sensitivity.png"), dpi=200)
    return L, {"base": base, "swing": swing}


def returns(d, out):
    ch, pre = d["cheque"], d["pre_money"]; post = pre + d.get("round_size", ch); own = ch / post; yrs = d["exit_year"] - d["entry_year"]
    if d.get("round_size", ch) < ch: raise SystemExit("cheque is larger than the round")

    def final(dl):
        o = own
        for x in dl:
            if not 0 <= x < 1: raise SystemExit("dilution must be a share such as 0.15")
            o *= 1 - x
        return o
    fo = final(d["later_dilution"]); L = ["| Entry | |", "|---|---|", f"| Cheque | ${ch:,.4g}M |", f"| Pre-money / post-money | ${pre:,.4g}M / ${post:,.4g}M |", f"| Ownership at entry | {own:.1%} |"]
    if d.get("arr_now"): L.append(f"| Pre-money as a multiple of ARR | {pre / d['arr_now']:.1f}x |")
    L += [f"| Ownership at exit after {len(d['later_dilution'])} later rounds | {fo:.1%} |", f"| Exit value that returns the cheque | ${ch / fo:,.0f}M |", f"| Exit value that returns the ${d['fund_size']:,.4g}M fund | ${d['fund_size'] / fo:,.0f}M |", "",
          "| Scenario | Revenue | Multiple | Exit | Our share | Proceeds | Times cheque | IRR | Share of fund | Probability |", "|---|---|---|---|---|---|---|---|---|---|"]
    rows, ps = [], [s.get("probability") for s in d["scenarios"]]
    for s in d["scenarios"]:
        o = final(s.get("later_dilution", d["later_dilution"])); ex = s["revenue"] * s["multiple"]; pr = ex * o; m = pr / ch
        irr = f"{m ** (1 / yrs) - 1:.0%}" if m > 0 else "-100%"; p = s.get("probability")
        rows.append({"name": s["name"], "exit": ex, "ownership": o, "proceeds": pr, "moic": m, "irr": irr})
        L.append(f"| {s['name']} | ${s['revenue']:,.4g}M | {s['multiple']}x | ${ex:,.0f}M | {o:.1%} | ${pr:,.0f}M | {m:.1f}x | {irr} | {pr / d['fund_size']:.0%} | {'not set' if p is None else format(p, '.0%')} |")
    ev = None
    if None not in ps:
        if abs(sum(ps) - 1) > .001: raise SystemExit(f"probabilities add to {sum(ps):.2f}, not 1; include the scenario where the money is lost")
        ev = sum(p * r["moic"] for p, r in zip(ps, rows)); L += ["", f"**Probability-weighted: {ev:.1f}x the cheque.** The probabilities are my judgement."]
    L += ["", "Assumes ordinary shares, no follow-on cheque and no liquidation preference. Low exits would pay differently under real terms."]
    plt = plot(); fig, ax = plt.subplots(figsize=(6.6, 3)); xs = range(len(rows)); ax.bar(xs, [r["proceeds"] for r in rows], color="#1F5FBF", width=.5)
    for i, r in enumerate(rows): ax.annotate(f"{r['moic']:.1f}x\n${r['proceeds']:,.0f}M", (i, r["proceeds"]), xytext=(0, 3), textcoords="offset points", ha="center")
    ax.set_xticks(list(xs)); ax.set_xticklabels([textwrap.fill(r["name"], 15) for r in rows]); ax.set_ylabel("Our proceeds, $M"); ax.margins(y=.25); fig.tight_layout(); fig.savefig(os.path.join(out, "returns.png"), dpi=200)
    return L, {"ownership_entry": own, "ownership_exit": fo, "break_even": ch / fo, "return_fund": d["fund_size"] / fo, "scenarios": rows, "expected_moic": ev}


def pct(xs, q):
    xs = sorted(xs); i = (len(xs) - 1) * q; a = int(i); b = min(a + 1, len(xs) - 1)
    return xs[a] + (xs[b] - xs[a]) * (i - a)


def valuation(d, out):
    import datetime
    from statistics import median
    R, tgt, warn, views, notes = d["round_size"], d["target_moic"], [], [], []
    M = d.get("metric", "ARR"); mine = d.get("ask_is_mine")
    keep = 1
    for x in d["later_dilution"]: keep *= 1 - x
    sc = [dict(s, exit=s.get("exit", s.get("revenue", 0) * s.get("multiple", 0))) for s in d["scenarios"]]
    if any("probability" not in s for s in sc) or abs(sum(s["probability"] for s in sc) - 1) > .001: raise SystemExit("every scenario needs a probability and they must add to 1")
    if not any(s["exit"] == 0 for s in sc): warn.append("no scenario where the money is lost")
    weighted = sum(s["probability"] * s["exit"] for s in sc) * keep              # expected value of today's shares, before dividing by the return needed
    if weighted <= 0: raise SystemExit("all exits are zero")
    lo, hi = d.get("sold_share", [.15, .25])
    views.append(("Ownership convention", R / hi - R, R / ((lo + hi) / 2) - R, R / lo - R)); notes.append(f"selling {lo:.0%} to {hi:.0%} of the company for ${R:g}M")
    adj = 1 + sum(a["pct"] for a in d.get("comp_adjust", [])) / 100
    if not .5 <= adj <= 1.5: raise SystemExit("adjustments add to more than 50%: find closer comparables instead")
    C, mult, price = [], [], []; now = datetime.date.today()
    for c in d.get("comps", []):
        if not c.get("source"): raise SystemExit(f"comparable {c['name']} has no source")
        known = "pre_money" in c; pre = c["pre_money"] if known else c["round_size"] / ((lo + hi) / 2) - c["round_size"]
        m = pre / c["arr"] if known and c.get("arr") else None
        y, mo = map(int, c["date"].split("-")); age = (now.year - y) * 12 + now.month - mo
        if age > 18: warn.append(f"{c['name']} is {age} months old")
        price.append(pre); mult += [m] if m else []
        C.append(f"| {c['name']} | {c['date']} | {c['round']} | ${pre:,.0f}M{'' if known else ' (implied)'} | {'not found' if not c.get('arr') else '$' + format(c['arr'], 'g') + 'M' + (' (' + c['arr_note'] + ')' if c.get('arr_note') else '')} | {'' if m is None else format(m, '.0f') + 'x'} | {c['source']} |")
    imp = sum("pre_money" not in c for c in d.get("comps", []))
    if len(price) < 4: warn.append(f"only {len(price)} comparable rounds; aim for four or more")
    if imp: warn.append(f"{imp} of {len(price)} comparable prices are implied from round size, not disclosed, so they partly repeat the ownership view")
    if mult and d.get("arr"):
        if len(mult) < 4: warn.append(f"comparables with both a disclosed price and {M}: {len(mult)}. The {M} multiple is weak")
        views.append((f"Comparables x {M}", *[pct(mult, q) * adj * d["arr"] for q in (.25, .5, .75)])); notes.append(f"middle multiple {median(mult):.0f}x, adjusted {adj - 1:+.0%}, on ${d['arr']:g}M")
    if len(price) >= 2: views.append(("Comparable round prices", *[pct(price, q) * adj for q in (.25, .5, .75)])); notes.append(f"{len(price)} rounds, adjusted {adj - 1:+.0%}")
    n = d.get("next_round")
    if n:
        v = [n["arr"][i] * n["multiple"][i] / n["step_up"][2 - i] - R for i in range(3)]
        views.append(("Next round, worked back", *v)); notes.append(f"${n['arr'][1]:g}M {M} in {n['months']} months at {n['multiple'][1]:g}x, needing a {n['step_up'][1]:g}x step-up")
    ceil = [weighted * f / tgt - R for f in (.5, 1, 1.5)]
    # the two comparable views share one data set, so together they get one vote
    comp = [v for v in views if v[0].startswith("Comparable")]; rest = [v for v in views if not v[0].startswith("Comparable")]
    vote = lambda i: median([v[i] for v in rest] + ([sum(v[i] for v in comp) / len(comp)] if comp else []))
    nxt = [v for v in views if v[0].startswith("Next")]
    # above the next-round middle, simply hitting the plan no longer earns the step-up
    lims = {"the return ceiling": ceil[1], **({"the next round: above it, hitting the plan no longer earns the step-up": nxt[0][2]} if nxt else {})}
    bind = min(lims, key=lims.get); walk = lims[bind]; fair = min(vote(2), walk); opening = min(vote(1), fair)
    ref = d.get("ask_pre", fair) + R
    if ref <= 0 or walk <= 0: warn.append("the ceiling is below the money going in: on these cases this is a pass at any price")
    big = [s for s in sc if ref > 0 and s["exit"] * keep / ref >= 10]; pb = sum(s["probability"] for s in big)
    base_rate = (sum(s["probability"] * s["exit"] * (.04 / pb if s in big and pb > .04 else 1) for s in sc) * keep / tgt - R)
    if pb > .10: warn.append(f"you give {pb:.0%} odds to a 10x or better; across 21,000 past financings it was about 4%. Say what this company has that they lacked")
    L = ["| View of the pre-money | Low | Middle | High | Rests on |", "|---|---|---|---|---|"]
    L += [f"| {v[0]} | {usd(v[1])} | {usd(v[2])} | {usd(v[3])} | {t} |" for v, t in zip(views, notes)]
    L += [f"| **Return ceiling** | {usd(ceil[0])} | {usd(ceil[1])} | {usd(ceil[2])} | {tgt:g}x weighted return; low and high make success half or 1.5 times as likely |", "",
          f"**Open near {usd(opening)}, fair near {usd(fair)}, walk away above {usd(walk)} pre-money.** This is a starting point; move it only for a stated reason.", f"What sets the walk-away price: {bind}.", "",
          f"If the odds of a 10x were cut to the historical 4%, the ceiling would be {usd(base_rate)}."]
    if d.get("ask_pre"): L.append(f"{'The price I propose' if mine else 'The asking price'} is ${d['ask_pre']:g}M: " + ("above the walk-away price." if d["ask_pre"] > walk else "between fair and walk-away." if d["ask_pre"] > fair else "at or below fair."))
    F = d["fund"]; L += ["", "### Price ladder", "", "| Pre-money | " + (f"Times {M} | " if d.get("arr") else "") + f"Share for ${R:g}M | At exit | Weighted return | Success must be | Exit to return the fund |" + (f" {M[0].upper() + M[1:]} needed at next round |" if n else ""), "|---" * (6 + bool(d.get("arr")) + bool(n)) + "|"]
    ladder = []
    for p in d["prices"]:
        post = p + R; w = weighted / post; need = tgt / w; row = {"pre": p, "share": R / post, "exit_share": R / post * keep, "weighted": w, "odds_needed": need, "return_fund": F["size"] / (R / post * keep)}
        if n: row["arr_next"] = post * n["step_up"][1] / n["multiple"][1]
        ladder.append(row)
        L.append(f"| ${p:g}M | " + (f"{p / d['arr']:.0f}x | " if d.get("arr") else "") + f"{R / post:.1%} | {row['exit_share']:.1%} | {w:.1f}x | " + (f"{need:.1f}x as likely as I think" if need > 1.05 else "as likely as I think" if need > .95 else f"only {need:.0%} as likely as I think") + f" | ${row['return_fund']:,.0f}M |" + (f" ${row['arr_next']:.1f}M |" if n else ""))
    price0 = d.get("ask_pre", fair); post = price0 + R; lim = {"Round on offer": R, f"Target of {F['target_ownership']:.0%} ownership": F["target_ownership"] * post,
           f"Cap of {F['max_share']:.0%} of the fund, after reserves": F["size"] * F["max_share"] / (1 + F.get("reserve_ratio", 1))}
    b = d.get("burn")
    if b: lim[f"Company's need: {b['months_to_milestone']} months plus 6 at ${b['monthly']:g}M a month"] = b["monthly"] * (b["months_to_milestone"] + 6)
    else: warn.append("no burn figure, so the cheque is not checked against what the company needs")
    why = min(lim, key=lim.get); ch = lim[why]; good = max([s for s in sc if s["exit"] * keep / post >= 3] or [s for s in sc if s["exit"]], key=lambda s: s["probability"]); back = ch / post * keep * good["exit"]
    L += ["", f"### Cheque, at ${price0:,.0f}M pre-money", "", "| Limit | Cheque |", "|---|---|"] + [f"| {k} | ${v:,.1f}M |" for k, v in lim.items()]
    L += ["", f"**Put in ${ch:,.1f}M for {ch / post:.1%}. The limit that decides it: {why[0].lower() + why[1:]}.** In the '{good['name']}' case this returns ${back:,.0f}M, or {back / F['size']:.0%} of the fund.",
          f"Hold ${ch * F.get('reserve_ratio', 1):,.1f}M in reserve for later rounds."]
    if back < .1 * F["size"]: warn.append("even the good case returns under 10% of the fund: this cheque does not matter to it")
    if C: L += ["", "### Comparable rounds", "", f"| Company | Date | Round | Pre-money | {M[0].upper() + M[1:]} then | Multiple | Source |", "|---|---|---|---|---|---|---|"] + C
    if d.get("comp_adjust"): L += ["", "Adjustments: " + "; ".join(f"{a['reason']} ({a['pct']:+g}%)" for a in d["comp_adjust"]) + "."]
    if warn: L += ["", "### Weak points in this valuation", ""] + [f"- {w[0].upper() + w[1:]}." for w in warn]
    plt = plot(); V = views + [("Return ceiling", *ceil)]; fig, ax = plt.subplots(figsize=(6.6, .55 * len(V) + 1.5))
    for i, v in enumerate(reversed(V)):
        if v[3] - v[1] < .5:
            ax.plot([v[2]], [i], "D", color="#1F5FBF"); ax.annotate(f"{v[2]:,.0f} (one data point)", (v[2], i), xytext=(0, 8), textcoords="offset points", ha="center", bbox=dict(fc="white", ec="none", pad=1)); continue
        ax.barh(i, v[3] - v[1], left=v[1], height=.45, color="#0B1F3F" if v[0] == "Return ceiling" else "#8FB3E8"); ax.plot([v[2]] * 2, [i - .22, i + .22], color="white", lw=2)
        ax.annotate(f"{v[1]:,.0f}", (v[1], i), xytext=(-4, 0), textcoords="offset points", ha="right", va="center"); ax.annotate(f"{v[3]:,.0f}", (v[3], i), xytext=(4, 0), textcoords="offset points", va="center")
    for x, t, ha in ((fair, f"Fair {fair:,.0f}  ", "right"), (walk, f"  Walk away {walk:,.0f}", "left")):
        ax.axvline(x, color="#C2410C", lw=1, ls="--"); ax.annotate(t, (x, len(V) - .45), ha=ha, color="#C2410C")
    ax.set_ylim(-.6, len(V) - .1); ax.set_yticks(range(len(V))); ax.set_yticklabels([v[0] for v in reversed(V)]); ax.set_xlabel("Pre-money, $M (white line = middle)"); ax.use_sticky_edges = False; ax.margins(x=.1)
    fig.tight_layout(); fig.savefig(os.path.join(out, "valuation_views.png"), dpi=200)
    fig, ax = plt.subplots(figsize=(6.6, 2.9)); xs = range(len(ladder)); ax.bar(xs, [r["weighted"] for r in ladder], width=.5, color=["#1F5FBF" if r["weighted"] >= tgt else "#C9CED6" for r in ladder])
    for i, r in enumerate(ladder): ax.annotate(f"{r['weighted']:.1f}x", (i, r["weighted"]), xytext=(0, 4), textcoords="offset points", ha="center", bbox=dict(fc="white", ec="none", pad=.8), zorder=5)
    ax.axhline(tgt, color="#C2410C", lw=1, ls="--"); ax.annotate(f"Needed: {tgt:g}x", (len(ladder) - .72, tgt), xytext=(0, 3), textcoords="offset points", color="#C2410C")
    ax.set_xlim(-.6, len(ladder) + .1); ax.set_xticks(list(xs)); ax.set_xticklabels([f"${r['pre']:g}M" for r in ladder]); ax.set_xlabel("Pre-money"); ax.set_ylabel("Weighted return"); ax.margins(y=.18); fig.tight_layout(); fig.savefig(os.path.join(out, "price_ladder.png"), dpi=200)
    return L, {"views": views, "ceiling": ceil, "opening": opening, "fair": fair, "walk_away": walk, "base_rate_ceiling": base_rate, "ladder": ladder, "cheque": ch, "cheque_limit": why, "warnings": warn}


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("market", "returns", "valuation"): sys.exit(__doc__)
    kind, src, out = sys.argv[1:]; os.makedirs(out, exist_ok=True)
    L, res = {"market": market, "returns": returns, "valuation": valuation}[kind](json.load(open(src)), out)
    open(os.path.join(out, kind + ".md"), "w").write("\n".join(L) + "\n"); json.dump(res, open(os.path.join(out, kind + "_result.json"), "w"), indent=1); print("\n".join(L))
