"""Writes the daily or weekly readings into readings.html from the real sky.
Usage:
  python3 tools/render.py daily  [YYYY-MM-DD]
  python3 tools/render.py weekly [YYYY-MM-DD]   (date = the Sunday the week starts)
  python3 tools/render.py monthly [YYYY-MM-DD]  (any date in the month)
  python3 tools/render.py yearly [YYYY]         (defaults to this year, or next year from 1 December)
Readings follow classical Chandra gochara (Moon transit from the natal Moon sign):
houses 1, 3, 6, 7, 10, 11 are favourable; 8 is Chandrashtama."""
import sys, os, re, json, subprocess, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIGNS = ["Mesha","Vrishabha","Mithuna","Karka","Simha","Kanya","Tula","Vrischika","Dhanu","Makara","Kumbha","Meena"]
EN = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
SYM = ["♈︎","♉︎","♊︎","♋︎","♌︎","♍︎","♎︎","♏︎","♐︎","♑︎","♒︎","♓︎"]

# Moon in house N from your Moon sign: (mood, text)
MOON = {
 1: ("good", "The Moon is in your own sign today. Feelings run strong and you notice your own needs more. A good day for self care and starting small personal things."),
 2: ("mixed", "The Moon moves through your 2nd house of money and family. Watch small spending and choose your words with care at home."),
 3: ("good", "The Moon in your 3rd house brings energy and courage. Good for short trips, calls, messages and getting pending tasks done."),
 4: ("mixed", "The Moon in your 4th house turns attention to home and mother. You may feel a little restless, so keep the day simple and rest well."),
 5: ("mixed", "The Moon in your 5th house can make the mind busy. Avoid quick money decisions. Creative work and time with children feel good."),
 6: ("good", "The Moon in your 6th house helps you beat obstacles. Good for clearing work, health routines and settling small disputes."),
 7: ("good", "The Moon in your 7th house brings focus to partners and people. A good day for meetings, teamwork and time with your spouse or partner."),
 8: ("care", "Chandrashtama day: the Moon is in your 8th house. Traditionally a day to avoid big decisions, arguments and risky travel. Keep things calm and steady."),
 9: ("mixed", "The Moon in your 9th house points to elders, teachers and faith. Progress may feel slow. A prayer, a walk or a talk with an elder helps."),
 10: ("good", "The Moon in your 10th house lights up work and reputation. A good day to show your work, speak to seniors and take charge."),
 11: ("good", "The Moon in your 11th house is one of its best spots. Gains, good news and help from friends are more likely today."),
 12: ("care", "The Moon in your 12th house can bring tiredness or extra spending. Rest, sleep early and keep money decisions for another day."),
}
MOOD = {"good": "Favourable", "mixed": "Mixed", "care": "Take care"}

# slow planet house from Moon sign, for weekly notes (classical gochara good houses)
GOOD = {"Jupiter": {2,5,7,9,11}, "Saturn": {3,6,11}, "Rahu": {3,6,11}, "Sun": {3,6,10,11}, "Mars": {3,6,11}, "Venus": {1,2,3,4,5,8,9,11,12}, "Mercury": {2,4,6,8,10,11}}
AREA = {1:"self and health",2:"money and family",3:"courage and siblings",4:"home and mother",5:"children and studies",6:"work and health routines",
        7:"partners and marriage",8:"sudden changes",9:"luck and elders",10:"career",11:"gains and friends",12:"expenses and rest"}

def sky(date, mode):
    out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "sky.py"), date.isoformat(), mode], capture_output=True, text=True, check=True).stdout
    return json.loads(out)

def fmt(d): return d.strftime("%-d %B %Y")

def ordn(h): return f'{h}{"st" if h==1 else "nd" if h==2 else "rd" if h==3 else "th"}'

def events_html(ev, title):
    if not ev: return ""
    rows = "".join(f'<li><span class="edate">{dt.date.fromisoformat(e["date"]).strftime("%a, %-d %b")}</span>{e["planet"]} {e["change"]}</li>' for e in ev)
    return f'<div class="events"><b>{title}</b><ul>{rows}</ul></div>'

def daily(date):
    s = sky(date, "day")
    moon = s["moon_sign_morning"] + (f' → {s["moon_sign_evening"]} by evening' if s["moon_sign_evening"] != s["moon_sign_morning"] else "")
    head = (f'<div class="datecard"><div class="dleft"><span class="dday">{date.strftime("%-d")}</span>'
            f'<span class="dmon">{date.strftime("%b %Y")}</span></div><div class="dright"><span class="dweek">{s["weekday"]}</span>'
            f'<div class="chips"><span class="chip">Moon: {moon}</span><span class="chip">Nakshatra: {s["nakshatra"]}</span>'
            f'<span class="chip">Tithi: {s["tithi"]}</span></div><span class="updated">Updated {fmt(date)}, 5 AM IST</span></div></div>')
    head += events_html(s["events_next_7_days"], "Coming up in the next 7 days")
    cards = []
    for i, rs in enumerate(SIGNS):
        h = s["signs"][rs]["moon_house"]; mood, text = MOON[h]
        cards.append(f'<div class="rcard {mood}" data-sign="{rs}"><div class="rtop"><span class="sym">{SYM[i]}</span><b>{rs}</b><small>{EN[i]}</small>'
                     f'<span class="pill">{MOOD[mood]}</span></div><p class="cdate">{date.strftime("%a, %-d %b %Y")} · Moon in your {ordn(h)} house</p><p>{text}</p></div>')
    return head + '<div class="rgrid">' + "".join(cards) + "</div>"

def weekly(start):
    w = sky(start, "week"); end = start + dt.timedelta(days=6)
    head = (f'<div class="datecard"><div class="dleft"><span class="dday">{start.strftime("%-d")}–{end.strftime("%-d")}</span>'
            f'<span class="dmon">{end.strftime("%b %Y") if start.month==end.month else start.strftime("%b")+" / "+end.strftime("%b %Y")}</span></div>'
            f'<div class="dright"><span class="dweek">Week of {start.strftime("%A, %-d %B")} to {end.strftime("%A, %-d %B %Y")}</span>'
            f'<span class="updated">Updated {start.strftime("%-d %B %Y")}, 5 AM IST</span></div></div>')
    strip = ""
    for d in w["days"]:
        dd = dt.date.fromisoformat(d["date"])
        strip += (f'<div class="dcell"><span class="dw">{dd.strftime("%a")}</span><span class="dn">{dd.strftime("%-d %b")}</span>'
                  f'<span class="dm">Moon in {d["moon_sign_morning"]}</span><span class="dk">{d["nakshatra"]}</span></div>')
    head += f'<div class="strip">{strip}</div>'
    head += events_html(w["events"], "Planet changes this week")
    ch = {rs: [] for rs in SIGNS}
    for d in w["days"]:
        ms = SIGNS.index(d["moon_sign_morning"])
        for i, rs in enumerate(SIGNS):
            if (ms - i) % 12 + 1 == 8: ch[rs].append(dt.date.fromisoformat(d["date"]).strftime("%a, %-d %b"))
    cards = []
    for i, rs in enumerate(SIGNS):
        hs = w["signs_start"][rs]["houses"]
        lines = []
        for pl in ["Jupiter", "Saturn", "Rahu", "Sun", "Mars", "Venus", "Mercury"]:
            h = hs[pl]; ok = h in GOOD[pl]
            lines.append((ok, f'{pl} in your {ordn(h)} house ({AREA[h]}): {"supportive" if ok else "needs patience"}'))
        good = sum(1 for o, _ in lines if o)
        mood = "good" if good >= 5 else "mixed" if good >= 3 else "care"
        tone = "A supportive week overall." if good >= 5 else "A mixed week. Good progress is possible with steady effort." if good >= 3 else "A week to go slow, plan carefully and avoid rushing."
        sat_h = hs["Saturn"]
        if sat_h in (12, 1, 2): tone += " You are in Sade Sati, so patience and discipline pay off."
        elif sat_h == 8: tone += " Saturn is in your 8th (Ashtama Shani), so avoid big risks."
        elif sat_h == 4: tone += " Saturn is in your 4th (Ardhashtama Shani), so look after home and health."
        chs = f'<p class="ch">Take care on: {"; ".join(ch[rs])} (Chandrashtama)</p>' if ch[rs] else '<p class="okdays">No Chandrashtama days this week</p>'
        lis = "".join(f'<li class="{ "ok" if o else "slow"}">{t}</li>' for o, t in lines[:4])
        cards.append(f'<div class="rcard {mood}" data-sign="{rs}"><div class="rtop"><span class="sym">{SYM[i]}</span><b>{rs}</b><small>{EN[i]}</small>'
                     f'<span class="pill">{MOOD[mood]}</span></div><p class="cdate">{start.strftime("%-d %b")} to {end.strftime("%-d %b %Y")}</p><p>{tone}</p><ul>{lis}</ul>{chs}</div>')
    return head + '<div class="rgrid">' + "".join(cards) + "</div>"

MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
SLOW = ["Jupiter", "Saturn", "Rahu", "Sun", "Mars", "Venus", "Mercury"]

def score(houses):
    """How many of the seven moving planets sit in a supportive house from the Moon sign."""
    ok = [pl for pl in SLOW if houses[pl] in GOOD[pl]]
    big = sum(1 for pl in ("Jupiter", "Saturn") if pl in ok)
    n = len(ok)
    return n, big, ("good" if n >= 5 else "mixed" if n >= 3 else "care")

def saturn_note(h):
    if h in (12, 1, 2): return "Sade Sati"
    if h == 8: return "Ashtama Shani"
    if h == 4: return "Ardhashtama Shani"
    return ""

def day_ranges(dates):
    """[date, ...] -> '3 to 4 Dec, 10 Dec, 20 to 22 Dec'"""
    if not dates: return ""
    runs = [[dates[0], dates[0]]]
    for d in dates[1:]:
        if (d - runs[-1][1]).days == 1: runs[-1][1] = d
        else: runs.append([d, d])
    return ", ".join(a.strftime("%-d %b") if a == b else f'{a.strftime("%-d")} to {b.strftime("%-d %b")}' for a, b in runs)

def monthly(first, today):
    m = sky(first, "month")
    last = dt.date.fromisoformat(m["days"][-1]["date"])
    sun_entry = next((e for e in m["events"] if e["planet"] == "Sun"), None)
    chips = f'<span class="chip">Sun in {m["sun_start"]}' + (f' → {sun_entry["change"][7:]} from {dt.date.fromisoformat(sun_entry["date"]).strftime("%-d %b")}' if sun_entry else "") + "</span>"
    for l in m["lunations"]:
        chips += f'<span class="chip">{l["event"].split(" (")[0]}: {dt.date.fromisoformat(l["date"]).strftime("%-d %b")}</span>'
    head = (f'<div class="datecard"><div class="dleft"><span class="dday">{first.strftime("%b")}</span><span class="dmon">{first.year}</span></div>'
            f'<div class="dright"><span class="dweek">{first.strftime("%B %Y")}, 1 to {last.day} {first.strftime("%B")}</span>'
            f'<div class="chips">{chips}</div><span class="updated">Updated {fmt(today)}</span></div></div>')
    ev = sorted([dict(date=l["date"], planet=l["event"], change="") for l in m["lunations"]] + m["events"], key=lambda e: e["date"])
    rows = "".join(f'<li><span class="edate">{dt.date.fromisoformat(e["date"]).strftime("%a, %-d %b")}</span>{e["planet"]}{" " + e["change"] if e["change"] else ""}</li>' for e in ev)
    head += f'<div class="events"><b>The sky this month</b><ul>{rows}</ul></div>' if rows else ""
    cards = []
    for i, rs in enumerate(SIGNS):
        hs = m["signs_mid"][rs]["houses"]
        n, big, mood = score(hs)
        tone = ("A supportive month overall." if mood == "good" else
                "A mixed month. Steady effort brings good results." if mood == "mixed" else
                "A month to go slow, plan carefully and avoid big risks.")
        sn = saturn_note(hs["Saturn"])
        if sn == "Sade Sati": tone += " You are in Sade Sati, so patience and discipline pay off."
        elif sn == "Ashtama Shani": tone += " Saturn is in your 8th (Ashtama Shani), so avoid big risks."
        elif sn == "Ardhashtama Shani": tone += " Saturn is in your 4th (Ardhashtama Shani), so look after home and health."
        sh = (SIGNS.index(m["sun_start"]) - i) % 12 + 1
        sun = f'The Sun is in your {ordn(sh)} house ({AREA[sh]})'
        if sun_entry:
            sh2 = sh % 12 + 1
            sun += f' until {(dt.date.fromisoformat(sun_entry["date"]) - dt.timedelta(days=1)).strftime("%-d %b")}, then your {ordn(sh2)} house ({AREA[sh2]}).'
        else: sun += " all month."
        lis = "".join(f'<li class="{"ok" if hs[pl] in GOOD[pl] else "slow"}">{pl} in your {ordn(hs[pl])} house ({AREA[hs[pl]]}): {"supportive" if hs[pl] in GOOD[pl] else "needs patience"}</li>'
                      for pl in ["Jupiter", "Saturn", "Rahu", "Mars", "Venus"])
        good_days, care_days = [], []
        for d in m["days"]:
            h = (SIGNS.index(d["moon_sign_morning"]) - i) % 12 + 1
            if h in (3, 6, 10, 11): good_days.append(dt.date.fromisoformat(d["date"]))
            if h == 8: care_days.append(dt.date.fromisoformat(d["date"]))
        cards.append(f'<div class="rcard {mood}" data-sign="{rs}"><div class="rtop"><span class="sym">{SYM[i]}</span><b>{rs}</b><small>{EN[i]}</small>'
                     f'<span class="pill">{MOOD[mood]}</span></div><p class="cdate">1 to {last.strftime("%-d %b %Y")} · planets as on 15 {first.strftime("%b")}</p>'
                     f'<p>{tone} {sun}</p><ul>{lis}</ul>'
                     f'<p class="okdays">Good days: {day_ranges(good_days)}</p>'
                     f'<p class="ch">Take care on: {day_ranges(care_days)} (Chandrashtama)</p></div>')
    return head + '<div class="rgrid">' + "".join(cards) + "</div>"

def periods(y, start_sign, events, planet, i):
    """Spans of the year a planet spends in each house from Moon sign i."""
    out, sign, frm = [], start_sign, dt.date(y, 1, 1)
    for e in events:
        if e["planet"] == planet and e["change"].startswith("enters "):
            d = dt.date.fromisoformat(e["date"])
            out.append((sign, frm, d - dt.timedelta(days=1))); sign, frm = e["change"][7:], d
    out.append((sign, frm, dt.date(y, 12, 31)))
    return [((SIGNS.index(sg) - i) % 12 + 1, a, b) for sg, a, b in out]

def span(a, b, y):
    if a == dt.date(y, 1, 1) and b == dt.date(y, 12, 31): return "all year"
    if a == dt.date(y, 1, 1): return f'till {b.strftime("%-d %b")}'
    if b == dt.date(y, 12, 31): return f'from {a.strftime("%-d %b")}'
    return f'{a.strftime("%-d %b")} to {b.strftime("%-d %b")}'

def yearly(y, today):
    Y = sky(dt.date(y, 1, 1), "year")
    st = Y["start"]
    def moves(pl):
        seq = [st[pl]] + [e["change"][7:] for e in Y["events"] if e["planet"] == pl and e["change"].startswith("enters ")]
        return f'{pl} in {seq[0]} all year' if len(seq) == 1 else f'{pl}: ' + " → ".join(seq)
    chips = "".join(f'<span class="chip">{moves(pl)}</span>' for pl in ("Jupiter", "Saturn", "Rahu"))
    head = (f'<div class="datecard"><div class="dleft"><span class="dday">{y}</span><span class="dmon">Year ahead</span></div>'
            f'<div class="dright"><span class="dweek">January to December {y}</span><div class="chips">{chips}</div>'
            f'<span class="updated">Updated {fmt(today)}</span></div></div>')
    head += events_html(Y["events"], f"Big planet moves in {y}")
    cards = []
    for i, rs in enumerate(SIGNS):
        sc = [score(Y["months"][k][rs]["houses"]) for k in range(12)]
        order = sorted(range(12), key=lambda k: (-sc[k][0], -sc[k][1], k))
        best = sorted(order[:3]); worst = sorted(order[-3:])
        jp = periods(y, st["Jupiter"], Y["events"], "Jupiter", i)
        sp = periods(y, st["Saturn"], Y["events"], "Saturn", i)
        rp = periods(y, st["Rahu"], Y["events"], "Rahu", i)
        jok = sum((b - a).days + 1 for h, a, b in jp if h in GOOD["Jupiter"])
        sok = sum((b - a).days + 1 for h, a, b in sp if h in GOOD["Saturn"])
        mood = "good" if jok > 182 and sok > 182 else "mixed" if jok > 182 or sok > 182 else "care"
        if jok > 182 and sok > 182: tone = f"Both Jupiter and Saturn support you for most of {y}. A year to build and grow."
        elif jok > 182: tone = f"Jupiter supports you for most of {y}, which brings help and growth."
        elif sok > 182: tone = f"Saturn supports you for most of {y}, so hard work brings solid results."
        else: tone = f"Jupiter and Saturn ask for patience for much of {y}. Slow, steady steps work best."
        sat = []
        for h, a, b in sp:
            n_ = saturn_note(h)
            if sat and sat[-1][0] == n_ and (a - sat[-1][2]).days == 1: sat[-1][2] = b
            else: sat.append([n_, a, b])
        sat = [x for x in sat if x[0]]
        if sat:
            parts = []
            for k, (n_, a, b) in enumerate(sat):
                parts.append(f'and again {span(a, b, y)}' if k and sat[k - 1][0] == n_ else f'{n_} {span(a, b, y)}')
            tone += " " + ", ".join(parts) + "."
        lis = ""
        for pl, ps in (("Jupiter", jp), ("Saturn", sp), ("Rahu", rp)):
            for h, a, b in ps:
                ok = h in GOOD[pl]
                lis += f'<li class="{"ok" if ok else "slow"}">{pl} in your {ordn(h)} house ({AREA[h]}) {span(a, b, y)}: {"supportive" if ok else "needs patience"}</li>'
        mk = ["good" if k in best else "care" if k in worst else "mixed" for k in range(12)]
        lab = {"good": "one of your best months", "care": "a careful month", "mixed": "an average month"}
        strip = "".join(f'<span class="ym {mk[k]}" title="{dt.date(y, k + 1, 1).strftime("%B")}: {lab[mk[k]]}">{MONTHS[k][0]}</span>' for k in range(12))
        cards.append(f'<div class="rcard {mood}" data-sign="{rs}"><div class="rtop"><span class="sym">{SYM[i]}</span><b>{rs}</b><small>{EN[i]}</small>'
                     f'<span class="pill">{ {"good": "Favourable", "mixed": "Mixed", "care": "Go slow"}[mood] }</span></div><p class="cdate">January to December {y}</p><p>{tone}</p>'
                     f'<div class="ystrip" aria-label="Month by month">{strip}</div><ul>{lis}</ul>'
                     f'<p class="okdays">Best months: {", ".join(dt.date(y, k + 1, 1).strftime("%B") for k in best)}</p>'
                     f'<p class="ch">Careful months: {", ".join(dt.date(y, k + 1, 1).strftime("%B") for k in worst)}</p></div>')
    return head + '<div class="rgrid">' + "".join(cards) + "</div>"

def write(block, html, page="readings.html"):
    p = os.path.join(ROOT, page); s = open(p).read()
    s, n = re.subn(rf"(<!-- {block}:START -->).*?(<!-- {block}:END -->)", lambda m: m.group(1) + html + m.group(2), s, flags=re.S)
    assert n == 1, block
    open(p, "w").write(s)

if __name__ == "__main__":
    mode = sys.argv[1]
    d = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 and mode != "yearly" else (dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(hours=5, minutes=30)).date()
    if mode == "daily":
        write("DAILY", daily(d))
        t = sky(d, "day")
        write("HOME_TODAY", f'<div class="tdate"><span class="d">{d.strftime("%-d")}</span><span class="m">{d.strftime("%B %Y")}, {t["weekday"]}</span></div>'
              f'<div class="chips"><span class="chip">Moon in {t["moon_sign_morning"]}</span><span class="chip">{t["nakshatra"]}</span><span class="chip">{t["tithi"]}</span></div>', "index.html")
    elif mode == "weekly":
        d = d - dt.timedelta(days=(d.weekday() + 1) % 7)  # back to Sunday
        write("WEEKLY", weekly(d))
    elif mode == "monthly":
        today = d; d = d.replace(day=1)
        write("MONTHLY", monthly(d, today))
    elif mode == "yearly":
        today = (dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(hours=5, minutes=30)).date()
        y = int(sys.argv[2]) if len(sys.argv) > 2 else today.year + (1 if today.month == 12 else 0)
        write("YEARLY", yearly(y, today)); d = y
    print("ok", mode, d)
