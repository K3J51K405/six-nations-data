# six-nations-data

Match information for a fan-made Six Nations 2027 tracker app. The app reads `matches.json` from the `main` branch each time it opens. Scores don't live here; the app gets those itself.

Run `python3 check.py` after every edit, and push only if it prints `OK`.

Each match in `matches.json`:

- `ko`: kick-off in UTC, like `2027-02-05T20:10Z`
- `venue`: `Stadium, City`
- `tvIE`, `tvUK`: `on` lists the channels (`RTÉ`, `Virgin Media`; `BBC`, `ITV`). `state` is `confirmed` (announced by the broadcaster or the tournament), `expected` (reported, not announced) or `tbc` (list both channels)
- `officials`: referee, assistant 1, assistant 2, video referee (TMO), foul play review (FPRO), each as `Name (Country)`
- `lineups` (optional): `home` and/or `away`, each 23 names in shirt order, 1 to 23
- `home`, `away` never change

Set `updated` to the date of the edit.
