#!/usr/bin/env python3
"""Checks matches.json before it is pushed. The app reads that file, so never push if this fails."""
import json, sys
from datetime import datetime, timedelta
d = json.load(open("matches.json", encoding="utf-8"))
E = []
BASE = {"R1M1":"IRE ENG 2027-02-05T20:10Z","R1M2":"SCO ITA 2027-02-06T14:10Z","R1M3":"FRA WAL 2027-02-06T16:40Z","R2M1":"ITA IRE 2027-02-13T14:10Z","R2M2":"SCO WAL 2027-02-13T16:40Z","R2M3":"ENG FRA 2027-02-14T15:10Z","R3M1":"WAL IRE 2027-02-20T14:10Z","R3M2":"ENG ITA 2027-02-20T16:40Z","R3M3":"FRA SCO 2027-02-21T15:10Z","R4M1":"SCO IRE 2027-03-05T20:10Z","R4M2":"ITA FRA 2027-03-06T14:10Z","R4M3":"WAL ENG 2027-03-06T16:40Z","R5M1":"ITA WAL 2027-03-13T14:10Z","R5M2":"ENG SCO 2027-03-13T16:40Z","R5M3":"IRE FRA 2027-03-13T20:10Z"}
CH = {"tvIE": {"RTÉ", "Virgin Media"}, "tvUK": {"BBC", "ITV"}}
def bad(i, m): E.append(f"{i}: {m}")
def text(s): return isinstance(s, str) and 2 <= len(s) <= 80 and "<" not in s and s == s.strip()
if set(d) != {"updated", "matches"}: E.append("top level must be exactly: updated, matches")
try: datetime.strptime(d["updated"], "%Y-%m-%d")
except Exception: E.append("updated must be YYYY-MM-DD")
if set(d["matches"]) != set(BASE): E.append("must hold exactly the 15 matches")
for i, m in d["matches"].items():
    if i not in BASE: continue
    h, a, ko = BASE[i].split()
    if set(m) - {"home","away","ko","venue","tvIE","tvUK","officials","lineups"}: bad(i, "unknown field")
    if (m.get("home"), m.get("away")) != (h, a): bad(i, "teams changed")
    try:
        if abs(datetime.strptime(m["ko"], "%Y-%m-%dT%H:%MZ") - datetime.strptime(ko, "%Y-%m-%dT%H:%MZ")) > timedelta(days=60): bad(i, "kick-off moved over 60 days")
    except Exception: bad(i, "ko must look like 2027-02-05T20:10Z (UTC)")
    if not text(m.get("venue")) or ", " not in m["venue"]: bad(i, "venue must be 'Stadium, City'")
    for k, ok in CH.items():
        t = m.get(k) or {}
        if t.get("state") not in ("confirmed", "expected", "tbc") or not t.get("on") or set(t["on"]) - ok: bad(i, f"{k} wrong")
        elif t["state"] == "tbc" and len(t["on"]) != 2: bad(i, f"{k}: tbc lists both channels")
    if len(m.get("officials", [])) != 5 or not all(text(o) for o in m["officials"]): bad(i, "officials: referee, 2 assistants, TMO, foul play review")
    L = m.get("lineups")
    if L is not None:
        if not L or set(L) - {"home", "away"}: bad(i, "lineups: home and/or away")
        for s, p in L.items():
            if len(p) != 23 or len(set(p)) != 23 or not all(text(x) for x in p): bad(i, f"{s} line-up needs 23 different names, shirt 1 to 23")
print("\n".join(E) or "OK"); sys.exit(bool(E))
