# The Astral Guide site

Static site, published by Netlify from the `main` branch (publish folder is the repo root).

## Automatic readings
- `tools/sky.py` works out the real sky (Swiss Ephemeris, sidereal, Lahiri ayanamsa, 6 AM IST).
- `tools/render.py daily` writes today's readings into `readings.html` (DAILY markers) and the "Today in the sky" box on `index.html` (HOME_TODAY markers).
- `tools/render.py weekly` writes this week's readings (week starts Sunday, between the WEEKLY markers).
- `tools/render.py monthly` writes this month's readings (run on the 1st, between the MONTHLY markers): good days, Chandrashtama days, Full and New Moon, planet changes.
- `tools/render.py yearly [YYYY]` writes the year ahead (between the YEARLY markers): Jupiter, Saturn and Rahu periods, best and careful months. Without a year it does this year, or next year from 1 December. Run once a year.
- Needs: `pip install pyswisseph` (use a virtual env if the system pip refuses to build it)

Rules: readings must come from the calculated positions only. Never invent planet positions, dates or events.
Plain simple English, no em dashes.
