# Obloc crowd stats

Logs how many guests are in the Obloc climbing gym (from the guest counter on obloc.ch)
every 15 minutes, and shows the busiest and quietest times.

- `collect.py` fetches the current count and appends it to `data.csv` (UTC timestamps).
- `.github/workflows/collect.yml` runs `collect.py` every 15 minutes and commits the new row.
  A failed fetch is allowed: the run stays green, no row is added, and no empty commit is made.
- `index.html` is a static page served by GitHub Pages; it loads `data.csv` and does all
  the number crunching in the browser (times shown in Swiss local time).

Local preview: `python3 -m http.server 8123`, then open http://localhost:8123
