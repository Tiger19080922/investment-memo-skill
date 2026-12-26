#!/usr/bin/env python3
"""Read-only audit of a company's public GitHub work, through the signed-in `gh` tool.
  github_audit.py OWNER OUT_DIR [--deep N] [--pypi NAME ...] [--npm NAME ...]
Writes audit.json and audit.md, and shallow-clones the N most relevant own repos to OUT_DIR/code for READING.
Never run, install or build cloned code: it is untrusted."""
import argparse, collections, concurrent.futures as cf, datetime as dt, json, os, re, subprocess, urllib.request

ap = argparse.ArgumentParser(); ap.add_argument("owner"); ap.add_argument("out")
ap.add_argument("--deep", type=int, default=3); ap.add_argument("--pypi", nargs="*", default=[]); ap.add_argument("--npm", nargs="*", default=[])
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); errors = []
NOW = dt.datetime.now(dt.timezone.utc)


def gh(path, *extra, quiet=False):
    p = subprocess.run(["gh", "api", path, *extra], capture_output=True, text=True, timeout=90)
    if p.returncode:
        if not quiet: errors.append(f"{path}: {p.stderr.strip()[:140]}")
        return None
    try: return json.loads(p.stdout or "null")
    except json.JSONDecodeError: errors.append(f"{path}: unreadable reply"); return None


def pages(path, cap=10, *extra):
    out = []; sep = "&" if "?" in path else "?"
    for i in range(1, cap + 1):
        d = gh(f"{path}{sep}per_page=100&page={i}", *extra)
        if not d: break
        out += d
        if len(d) < 100: return out, False
    else: return out, True
    return out, False


def age(s): return (NOW - dt.datetime.fromisoformat(s.replace("Z", "+00:00"))).days if s else None


def repo(r):
    n = r["full_name"]
    since = (NOW - dt.timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ")
    commits, more = pages(f"repos/{n}/commits?since={since}", 5)
    authors = collections.Counter(((c.get("author") or {}).get("login") or c["commit"]["author"]["name"]) for c in commits)
    months = collections.Counter(c["commit"]["author"]["date"][:7] for c in commits)
    tree = gh(f"repos/{n}/git/trees/{r['default_branch']}?recursive=1", quiet=True) or {}
    files = [t["path"] for t in tree.get("tree", []) if t["type"] == "blob"]
    low = [f.lower() for f in files]
    issues, imore = pages(f"repos/{n}/issues?state=all", 3)
    real = [i for i in issues if "pull_request" not in i]
    team = set(authors) | {a.owner}
    rel = gh(f"repos/{n}/releases?per_page=100") or []
    d = {"name": n, "url": r["html_url"], "about": r["description"], "fork": r["fork"], "archived": r["archived"], "stars": r["stargazers_count"],
         "forks": r["forks_count"], "licence": (r["license"] or {}).get("spdx_id"), "created": r["created_at"][:10],
         "last_push": r["pushed_at"][:10], "days_since_push": age(r["pushed_at"]), "languages": gh(f"repos/{n}/languages") or {},
         "commits_12m": len(commits), "commits_capped": more, "authors_12m": authors.most_common(8), "commits_by_month": dict(sorted(months.items())),
         "issues_seen": len(real), "issues_capped": imore, "issues_open": sum(i["state"] == "open" for i in real),
         "issues_from_outsiders": sum((i.get("user") or {}).get("login") not in team for i in real),
         "releases": len(rel), "latest_release": (rel[0]["published_at"] or "")[:10] if rel else None, "files": len(files),
         "tree_truncated": tree.get("truncated", False), "test_files": sum("test" in f or "spec" in f for f in low),
         "ci": any(f.startswith(".github/workflows/") for f in low), "docs_files": sum(f.endswith((".md", ".rst")) for f in low)}
    names = [f for f in files if "/" not in f and f.lower().split(".")[0] in ("readme", "notice", "upstream", "third_party_notices")]
    if r["fork"]: d["upstream_signs"] = ["GitHub marks it as a fork"]
    else:
        hits = [r["description"] or ""]
        for f in names[:4]:
            p = subprocess.run(["gh", "api", f"repos/{n}/contents/{f}", "-H", "Accept: application/vnd.github.raw"], capture_output=True, text=True, timeout=60)
            if not p.returncode: hits += [f"{f}: {l.strip()}" for l in p.stdout.splitlines()]
        d["upstream_signs"] = [h[:220] for h in hits if re.search(r"\bfork(ed)? (of|from)\b|\bderived from\b|\bbased on\b.*github\.com", h, re.I)][:4]
    first = min((c["commit"]["author"]["date"][:10] for c in commits), default=None)
    if first and not more and age(first + "T00:00:00Z") - age(d["created"] + "T00:00:00Z") > 180: d["upstream_signs"].append(f"history starts {first}, before the repo was created {d['created']}")
    return d


who = gh(f"users/{a.owner}")
if not who: raise SystemExit(f"No GitHub account '{a.owner}'. Check the link on the company site; do not guess.")
repos, _ = pages(f"users/{a.owner}/repos?type=owner&sort=pushed", 3)
own = sorted([r for r in repos if not r["fork"]], key=lambda r: (-r["stargazers_count"], r["pushed_at"]))[:15]
with cf.ThreadPoolExecutor(4) as ex: rows = list(ex.map(repo, own))


def web(url):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
    except Exception as e: errors.append(f"{url}: {e}"); return None


pk = {}
for p in a.pypi:
    m, s = web(f"https://pypi.org/pypi/{p}/json"), web(f"https://pypistats.org/api/packages/{p}/recent")
    pk["pypi:" + p] = {"version": m and m["info"]["version"], "releases": m and len(m["releases"]), "downloads": s and s["data"]}
for p in a.npm: pk["npm:" + p] = web(f"https://api.npmjs.org/downloads/point/last-month/{p}")

cloned = []
code = os.path.join(a.out, "code"); os.makedirs(code, exist_ok=True)
for d in sorted(rows, key=lambda d: (-d["commits_12m"], -d["stars"]))[:a.deep]:
    dest = os.path.join(code, d["name"].split("/")[1])
    if os.path.exists(dest): cloned.append(dest); continue
    p = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-c", "core.symlinks=false", "clone", "-q", "--depth", "1", "--no-recurse-submodules", d["url"], dest],
                       capture_output=True, text=True, timeout=180, env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1", "GIT_TERMINAL_PROMPT": "0"})
    if p.returncode: errors.append(f"clone {d['name']}: {p.stderr.strip()[:140]}")
    else: cloned.append(dest)

res = {"owner": a.owner, "type": who["type"], "account_created": who["created_at"][:10], "website": who.get("blog"), "followers": who["followers"],
       "public_repos": who["public_repos"], "forks_skipped": sum(r["fork"] for r in repos), "audited": len(rows), "repos": rows, "packages": pk,
       "cloned": cloned, "errors": errors, "accessed": NOW.strftime("%Y-%m-%d")}
json.dump(res, open(os.path.join(a.out, "audit.json"), "w"), indent=1)
L = [f"# GitHub audit: {a.owner} ({res['accessed']})", "", f"{who['type']}, created {res['account_created']}, website on account: {res['website'] or 'none'}. "
     f"{who['public_repos']} public repos; {res['forks_skipped']} forks skipped; {len(rows)} audited.", "",
     "| Repo | Stars | Commits 12m | Authors | Last push | Licence | Tests | CI | Releases | Outsider issues |", "|---|---|---|---|---|---|---|---|---|---|"]
for d in rows:
    L.append(f"| [{d['name'].split('/')[1]}]({d['url']}) | {d['stars']} | {d['commits_12m']}{'+' if d['commits_capped'] else ''} | {len(d['authors_12m'])} | {d['last_push']} | "
             f"{d['licence'] or 'none'} | {d['test_files']}/{d['files']} | {'yes' if d['ci'] else 'no'} | {d['releases']} | {d['issues_from_outsiders']}{'+' if d['issues_capped'] else ''} |")
for d in rows:
    if d["upstream_signs"]: L.append(f"\n**Check origin: {d['name']}.** Stars, commits, files and tests may belong to someone else's project. " + " / ".join(d["upstream_signs"]))
    if d["commits_12m"] >= 20: L.append(f"\nTop authors, {d['name']}: " + ", ".join(f"{k} {v}" for k, v in d["authors_12m"]) + ". Which of them work here?")
if pk: L += ["", "Packages: " + json.dumps(pk)]
if errors: L += ["", "Could not read:"] + ["- " + e for e in errors]
open(os.path.join(a.out, "audit.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L)); print("\nCloned for reading only:", *cloned, sep="\n  ")
