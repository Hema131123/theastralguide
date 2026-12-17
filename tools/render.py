"""Writes the daily or weekly readings into readings.html from the real sky.
Usage:
  python3 tools/render.py daily  [YYYY-MM-DD]
  python3 tools/render.py weekly [YYYY-MM-DD]   (date = the Sunday the week starts)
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

def write(block, html, page="readings.html"):
    p = os.path.join(ROOT, page); s = open(p).read()
    s, n = re.subn(rf"(<!-- {block}:START -->).*?(<!-- {block}:END -->)", lambda m: m.group(1) + html + m.group(2), s, flags=re.S)
    assert n == 1, block
    open(p, "w").write(s)

if __name__ == "__main__":
    mode = sys.argv[1]
    d = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else (dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)).date()
    if mode == "daily":
        write("DAILY", daily(d))
        t = sky(d, "day")
        write("HOME_TODAY", f'<div class="tdate"><span class="d">{d.strftime("%-d")}</span><span class="m">{d.strftime("%B %Y")}, {t["weekday"]}</span></div>'
              f'<div class="chips"><span class="chip">Moon in {t["moon_sign_morning"]}</span><span class="chip">{t["nakshatra"]}</span><span class="chip">{t["tithi"]}</span></div>', "index.html")
    elif mode == "weekly":
        d = d - dt.timedelta(days=(d.weekday() + 1) % 7)  # back to Sunday
        write("WEEKLY", weekly(d))
    print("ok", mode, d)
