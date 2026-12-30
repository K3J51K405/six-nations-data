# Club Rugby Tracker data

`extra.json` holds what the app can't get from its scores feed: free-to-air TV channels and match officials. The app reads it each time it opens. Fixtures, scores, tables and line-ups come from the feed, so they don't belong here.

Run `python3 clubs/check.py` after every edit, and push only if it ends with `OK`. Competition and club ids are listed in `check.py`.

- `season`: the year the season ends. `2027` is 2026/27. Entries only show in that season
- `updated`: date of the last edit. The app ignores a file older than the one it has
- `tv`: `"competition|home club|away club"`, then `IE` and/or `UK` with the **extra** channels, such as `TG4`, `S4C`, `BBC iPlayer` or `ITV`. The app labels these as free, so list free-to-air channels only. Premier Sports (URC, Top 14 and both cups) and TNT Sports (Prem) are built in
- `officials`: the same key, then `date` (match date, UTC) and `names`: the referee alone, or the referee, two assistants and video referee (TMO), each as `Name (Country)`. They show only if the date matches

At the start of a new season, clear `tv` and `officials` and change `season`.
