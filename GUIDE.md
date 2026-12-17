# The Astral Guide site

Static site, published by Netlify from the `main` branch (publish folder is the repo root).

## Automatic readings
- `tools/sky.py` works out the real sky (Swiss Ephemeris, sidereal, Lahiri ayanamsa, 6 AM IST).
- `tools/render.py daily` writes today's readings into `readings.html` (DAILY markers) and the "Today in the sky" box on `index.html` (HOME_TODAY markers).
- `tools/render.py weekly` writes this week's readings (week starts Sunday, between the WEEKLY markers).
- Needs: `pip install --break-system-packages pyswisseph`

Rules: readings must come from the calculated positions only. Never invent planet positions, dates or events.
Plain simple English, no em dashes.
