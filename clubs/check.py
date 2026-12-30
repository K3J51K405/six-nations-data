#!/usr/bin/env python3
"""Checks extra.json for the Club Rugby Tracker app. Never push unless this prints OK. Run from any folder."""
import json, os, re, sys
from datetime import date
COMPS = {"270557": "URC", "267979": "Prem", "270559": "Top 14", "271937": "Champions Cup", "272073": "Challenge Cup"}
CLUBS = {"25925": "Munster", "25924": "Leinster", "25926": "Ulster", "25923": "Connacht", "25952": "Glasgow Warriors", "25951": "Edinburgh",
 "25965": "Cardiff", "25968": "Ospreys", "25966": "Scarlets", "25967": "Dragons", "25927": "Benetton", "167124": "Zebre", "25953": "Bulls",
 "25958": "Lions", "25961": "Sharks", "25962": "Stormers", "25898": "Bath", "25899": "Bristol Bears", "116227": "Exeter Chiefs",
 "25900": "Gloucester", "25901": "Harlequins", "25903": "Leicester Tigers", "25906": "Newcastle Red Bulls", "25907": "Northampton Saints",
 "25908": "Sale Sharks", "25909": "Saracens", "25922": "Toulouse", "119318": "La Rochelle", "143737": "Bordeaux-Begles", "25917": "Clermont",
 "99855": "Racing 92", "25986": "Toulon", "25918": "Montpellier", "25921": "Stade Francais", "143736": "Lyon", "25916": "Castres",
 "270567": "Pau", "25912": "Bayonne", "25920": "Perpignan", "289337": "Vannes"}
URC, PREM = set(list(CLUBS)[:16]), set(list(CLUBS)[16:26])
TOP14 = set(list(CLUBS)[26:])
E = []
text = lambda s: isinstance(s, str) and 2 <= len(s) < 60 and s == s.strip() and not re.search(r"[<>]", s)
def day(s):
    try: return date.fromisoformat(s) if re.fullmatch(r"\d{4}-\d\d-\d\d", s) else None
    except Exception: return None
def key(k):
    p = k.split("|")
    if len(p) != 3 or p[0] not in COMPS or p[1] not in CLUBS or p[2] not in CLUBS or p[1] == p[2]: E.append(f"{k}: must be competition|home club|away club, using the ids in this file"); return k
    if (p[0] == "270557" and not {p[1], p[2]} <= URC) or (p[0] == "267979" and not {p[1], p[2]} <= PREM) or (p[0] == "270559" and not {p[1], p[2]} <= TOP14): E.append(f"{k}: a club is not in that league")
    return f"{COMPS[p[0]]}: {CLUBS[p[1]]} v {CLUBS[p[2]]}"
try: d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "extra.json"), encoding="utf-8"))
except Exception as e: sys.exit(f"extra.json: {e}")
if set(d) != {"season", "updated", "tv", "officials"}: sys.exit("needs exactly season, updated, tv, officials")
S = d["season"]
if type(S) is not int or not 2027 <= S < 2100: E.append("season: the year it ends, such as 2027"); S = 2027
if not day(d["updated"]) or day(d["updated"]) > date.today(): E.append("updated: today's date as YYYY-MM-DD")
for k, v in d["tv"].items():
    n = key(k)
    if not isinstance(v, dict) or not v or set(v) - {"IE", "UK"} or not all(isinstance(c, list) and c and all(map(text, c)) for c in v.values()): E.append(f"{n}: tv needs IE and/or UK, each a list of channels")
for k, v in d["officials"].items():
    n = key(k)
    if not isinstance(v, dict) or set(v) != {"date", "names"}: E.append(f"{n}: officials needs date and names"); continue
    x = day(v["date"])
    if not x or not date(S - 1, 8, 1) <= x <= date(S, 7, 31): E.append(f"{n}: date must be the match date, inside the season")
    if not isinstance(v["names"], list) or len(v["names"]) not in (1, 4) or not all(text(o) and re.search(r" \(.+\)$", o) for o in v["names"]): E.append(f"{n}: names is the referee alone, or referee, 2 assistants, TMO, each as Name (Country)")
    print("officials", v["date"] if x else "?", n)
for k in d["tv"]: 
    if not E: print("tv", key(k), d["tv"][k])
print("\n".join(E) or "OK"); sys.exit(bool(E))
