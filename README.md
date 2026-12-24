# six-nations-data

Match information for a fan-made app, Six Nations Tracker. Each time it opens, the app reads `index.json` and the current season's file (`2027.json` and so on) from the `main` branch. It gets live scores itself.

Run `python3 check.py` after every edit, and push only if it ends with `OK`. Look into any `WARNING`.

**index.json** lists the seasons and which one is current (always the newest). Add a year only in the same push as its complete season file. Old season files stay.

**A season file**

- `season`, `updated` (date of the last edit)
- `free`: whether every match is free to air in Ireland (`IE`) and the UK (`UK`)
- `players` (optional): links for new channels, as `"Channel": ["Player name", "https://..."]`. RTÉ, Virgin Media, BBC and ITV are built into the app
- `lastTable`: the previous season's final table, as team, P, W, D, L, points difference, bonus points, points
- `matches`: `R1M1` to `R5M3`, three a round in kick-off order

**A match**

- `home`, `away`: `IRE`, `ENG`, `SCO`, `ITA`, `FRA`, `WAL`
- `ko`: kick-off in UTC, like `2027-02-05T20:10Z`
- `venue`: `Stadium, City`
- `trophy` (optional): `name`, and `held`, the team holding it before this match. If a trophy match is drawn, the holder keeps it
- `last`: the previous season's result, like `England 21–42 Ireland`
- `tvIE`, `tvUK` (optional): `on` lists the channels. `state` is `confirmed` (announced), `expected` (reported, not announced) or `tbc` (the possible channels)
- `officials` (optional): referee, assistant 1, assistant 2, video referee (TMO), foul play review (FPRO), each as `Name (Country)`
- `lineups` (optional): `home` and/or `away`, each 23 names in shirt order, 1 to 23
- `result` (once played): `score` and `tries`, each `[home, away]`. A penalty try counts as a try
