"""Works out the real sky for a date and what it means for each Moon sign.
Usage: python3 tools/sky.py 2026-12-18  (date in IST; defaults to today)
Prints JSON. Sidereal zodiac, Lahiri ayanamsa, Swiss Ephemeris (Moshier)."""
import sys, json, datetime as dt
import swisseph as swe

swe.set_sid_mode(swe.SIDM_LAHIRI)
FL = swe.FLG_SIDEREAL | swe.FLG_SPEED | swe.FLG_MOSEPH
SIGNS = ["Mesha","Vrishabha","Mithuna","Karka","Simha","Kanya","Tula","Vrischika","Dhanu","Makara","Kumbha","Meena"]
EN = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
NAK = ["Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu","Pushya","Ashlesha","Magha",
       "Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Mula",
       "Purva Ashadha","Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati"]
TITHI = ["Pratipada","Dwitiya","Tritiya","Chaturthi","Panchami","Shashthi","Saptami","Ashtami","Navami","Dashami",
         "Ekadashi","Dwadashi","Trayodashi","Chaturdashi"]
P = {"Sun":swe.SUN,"Moon":swe.MOON,"Mars":swe.MARS,"Mercury":swe.MERCURY,"Jupiter":swe.JUPITER,
     "Venus":swe.VENUS,"Saturn":swe.SATURN,"Rahu":swe.MEAN_NODE}

def jd(d, hour_ist):
    return swe.julday(d.year, d.month, d.day, hour_ist - 5.5)

def sky(j):
    out = {}
    for n, i in P.items():
        r = swe.calc_ut(j, i, FL)[0]
        out[n] = dict(lon=r[0] % 360, retro=r[3] < 0 and n != "Rahu")
    out["Ketu"] = dict(lon=(out["Rahu"]["lon"] + 180) % 360, retro=False)
    for v in out.values():
        v["sign"] = SIGNS[int(v["lon"] // 30)]
    return out

def tithi(s):
    t = int(((s["Moon"]["lon"] - s["Sun"]["lon"]) % 360) // 12)
    paksha = "Shukla" if t < 15 else "Krishna"
    k = t % 15
    name = "Purnima" if t == 14 else "Amavasya" if t == 29 else TITHI[k]
    return f"{paksha} {name}"

def day(d):
    s6, s18 = sky(jd(d, 6)), sky(jd(d, 18))
    moon_morning, moon_evening = s6["Moon"]["sign"], s18["Moon"]["sign"]
    res = dict(date=d.isoformat(), weekday=d.strftime("%A"),
               nakshatra=NAK[int(s6["Moon"]["lon"] // (360/27))], tithi=tithi(s6),
               moon_sign_morning=moon_morning, moon_sign_evening=moon_evening,
               planets={n: dict(sign=v["sign"], deg=round(v["lon"] % 30, 1), retro=v["retro"]) for n, v in s6.items()})
    signs = {}
    for i, rs in enumerate(SIGNS):
        h = lambda pl: (SIGNS.index(s6[pl]["sign"]) - i) % 12 + 1
        signs[rs] = dict(english=EN[i], moon_house=h("Moon"),
                         moon_house_evening=(SIGNS.index(moon_evening) - i) % 12 + 1,
                         houses={pl: h(pl) for pl in s6},
                         chandrashtama=h("Moon") == 8)
    res["signs"] = signs
    return res

def changes(d0, days):
    """Sign changes and retrograde turns for planets other than the Moon."""
    ev = []; prev = sky(jd(d0, 6))
    for k in range(1, days + 1):
        d = d0 + dt.timedelta(days=k); cur = sky(jd(d, 6))
        for n in cur:
            if n == "Moon": continue
            if cur[n]["sign"] != prev[n]["sign"]:
                ev.append(dict(date=d.isoformat(), planet=n, change=f"enters {cur[n]['sign']}"))
            if cur[n]["retro"] != prev[n]["retro"]:
                ev.append(dict(date=d.isoformat(), planet=n, change="turns retrograde" if cur[n]["retro"] else "turns direct"))
        prev = cur
    return ev

if __name__ == "__main__":
    d = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else (dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)).date()
    mode = sys.argv[2] if len(sys.argv) > 2 else "day"
    if mode == "week":
        out = dict(week_start=d.isoformat(), days=[day(d + dt.timedelta(days=k)) for k in range(7)], events=changes(d, 7))
        for x in out["days"]: x.pop("signs")
        out["signs_start"] = day(d)["signs"]
    else:
        out = day(d); out["events_next_7_days"] = changes(d, 7)
    print(json.dumps(out, indent=1))
