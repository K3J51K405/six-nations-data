#!/usr/bin/env python3
"""Checks index.json and every season file. The app reads them, so never push unless this prints OK."""
import json, re, subprocess, sys
from datetime import datetime, timedelta
E, W = [], []
TEAMS = {"IRE": "Ireland", "ENG": "England", "SCO": "Scotland", "ITA": "Italy", "FRA": "France", "WAL": "Wales"}
IDS = [f"R{r}M{m}" for r in range(1, 6) for m in (1, 2, 3)]
def text(s): return isinstance(s, str) and 2 <= len(s) <= 80 and "<" not in s and s == s.strip()
def when(s): return datetime.strptime(s, "%Y-%m-%dT%H:%MZ")
def nums(v): return isinstance(v, list) and len(v) == 2 and all(type(n) is int and 0 <= n < 200 for n in v)

def table(s):
    """Final table worked out from a season's results, or None while any result is missing."""
    t = {k: dict(p=0, w=0, d=0, l=0, pd=0, bp=0, pts=0, tr=0) for k in TEAMS}
    for m in s["matches"].values():
        if "result" not in m: return None
        sc, tr = m["result"]["score"], m["result"]["tries"]
        for i, k in enumerate((m["home"], m["away"])):
            r, g = t[k], sc[i] - sc[1 - i]
            b = (tr[i] >= 4) + (-7 <= g < 0)
            r["p"] += 1; r["pd"] += g; r["bp"] += b; r["tr"] += tr[i]
            r["w" if g > 0 else "l" if g else "d"] += 1
            r["pts"] += b + (4 if g > 0 else 0 if g else 2)
    for r in t.values(): r["pts"] += 3 * (r["w"] == 5)
    o = sorted(t, key=lambda k: (-t[k]["pts"], -t[k]["pd"], -t[k]["tr"]))
    return [[k] + [t[k][c] for c in ("p", "w", "d", "l", "pd", "bp", "pts")] for k in o]

def check(y, s, prev, saved):
    bad = lambda i, m: E.append(f"{y} {i}: {m}")
    if s.get("season") != y: bad("file", "season must equal the file name")
    if set(s) - {"season", "updated", "free", "players", "lastTable", "matches"}: bad("file", "unknown top-level field")
    try: datetime.strptime(s["updated"], "%Y-%m-%d")
    except Exception: bad("file", "updated must be YYYY-MM-DD")
    if set(s.get("free", {})) != {"IE", "UK"}: bad("file", "free needs IE and UK, true or false")
    for n, p in s.get("players", {}).items():
        if not (text(n) and len(p) == 2 and text(p[0]) and p[1].startswith("https://")): bad("players", "must be name: [label, https link]")
    L = s.get("lastTable", [])
    if [len(r) for r in L] != [8] * 6 or {r[0] for r in L} != set(TEAMS): bad("lastTable", "needs all six teams with P W D L PD BP Pts")
    else:
        for k, p, w, d, l, pd, bp, pts in L:
            if p != 5 or w + d + l != 5 or pts != 4 * w + 2 * d + bp + 3 * (w == 5): bad("lastTable", f"{k} does not add up")
        if sum(r[5] for r in L) or sum(r[2] for r in L) != sum(r[4] for r in L): bad("lastTable", "wins, losses or points difference do not balance")
        if [r[7] for r in L] != sorted((r[7] for r in L), reverse=True): bad("lastTable", "not in order")
        if prev and table(prev) and table(prev) != L: bad("lastTable", f"differs from {y-1} results, expected {table(prev)}")
    M = s.get("matches", {})
    if sorted(M) != IDS: bad("matches", "needs R1M1 to R5M3"); return
    if len({frozenset((m["home"], m["away"])) for m in M.values()}) != 15: bad("matches", "every pair must meet exactly once")
    for r in range(1, 6):
        if {t for n in (1, 2, 3) for t in (M[f"R{r}M{n}"]["home"], M[f"R{r}M{n}"]["away"])} != set(TEAMS): bad(f"R{r}", "each team plays once a round")
    pm = {frozenset((m["home"], m["away"])): m for m in prev["matches"].values()} if prev else {}
    last = None
    for i in IDS:
        m = M[i]; h, a = m["home"], m["away"]
        if set(m) - {"home", "away", "ko", "venue", "trophy", "last", "tvIE", "tvUK", "officials", "lineups", "result"}: bad(i, "unknown field")
        try:
            k = when(m["ko"])
            if k.year != y or k.month > 4: bad(i, "kick-off outside January to April of the season")
            if i.endswith("M1") and last and k < last: W.append(f"{y} {i}: starts before the previous round ended")
            last = max(last or k, k)
            if saved:
                o = saved["matches"][i]
                if (o["home"], o["away"]) != (h, a): bad(i, "teams differ from the pushed file")
                if abs(when(o["ko"]) - k) > timedelta(days=60): bad(i, "kick-off moved over 60 days")
                if "result" in o and "result" not in m: bad(i, "a saved result was removed")
        except ValueError: bad(i, "ko must look like 2027-02-05T20:10Z (UTC)")
        if not text(m.get("venue")) or ", " not in m["venue"]: bad(i, "venue must be 'Stadium, City'")
        for c in ("tvIE", "tvUK"):
            t = m.get(c)
            if t and (t.get("state") not in ("confirmed", "expected", "tbc") or not t.get("on") or not all(map(text, t["on"]))): bad(i, f"{c} wrong")
        if "trophy" in m and not (text(m["trophy"].get("name")) and m["trophy"].get("held") in (h, a)): bad(i, "trophy needs a name and held by one of the two teams")
        if "officials" in m and not (len(m["officials"]) == 5 and all(map(text, m["officials"]))): bad(i, "officials: referee, 2 assistants, TMO, foul play review")
        for side, p in m.get("lineups", {}).items():
            if side not in ("home", "away") or len(p) != 23 or len(set(p)) != 23 or not all(map(text, p)): bad(i, f"{side} line-up needs 23 different names, shirt 1 to 23")
        if "result" in m:
            r = m["result"]
            if set(r) != {"score", "tries"} or not nums(r["score"]) or not nums(r["tries"]) or any(5 * t > p for t, p in zip(r["tries"], r["score"])): bad(i, "result needs score [home, away] and tries [home, away] that fit together")
            elif when(m["ko"]) > datetime.utcnow(): bad(i, "result before kick-off")
        if m.get("last") and not re.fullmatch(r"(\w+) \d+–\d+ (\w+)", m["last"]): bad(i, "last must look like 'England 21–42 Ireland'")
        p = pm.get(frozenset((h, a)))
        if p:
            if p["home"] == h: W.append(f"{y} {i}: same home team as {y-1}. They normally swap, so double-check the source")
            if "result" in p:
                q = p["result"]["score"]; want = f"{TEAMS[p['home']]} {q[0]}–{q[1]} {TEAMS[p['away']]}"
                if m.get("last") != want: bad(i, f"last should be '{want}'")

if __name__ == "__main__":
    import warnings; warnings.simplefilter("ignore")
    ix = json.load(open("index.json"))
    if set(ix) != {"current", "seasons"} or ix["seasons"] != sorted(set(ix["seasons"])) or not ix["seasons"] or ix["current"] != ix["seasons"][-1]: E.append("index: seasons in order, current is the newest")
    S = {}
    for y in ix["seasons"]:
        try: S[y] = json.load(open(f"{y}.json", encoding="utf-8"))
        except Exception as e: E.append(f"{y}.json: {e}")
    for y, s in S.items():
        old = subprocess.run(["git", "show", f"origin/main:{y}.json"], capture_output=True, text=True)
        try: check(y, s, S.get(y - 1), json.loads(old.stdout) if old.returncode == 0 else None)
        except Exception as e: E.append(f"{y}: {type(e).__name__} {e}")
    for w in W: print("WARNING", w)
    print("\n".join(E) or "OK"); sys.exit(bool(E))
