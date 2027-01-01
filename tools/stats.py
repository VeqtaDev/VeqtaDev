import datetime as dt, json, os, sys, urllib.request
from svgkit import *

USER = os.environ.get("PROFILE_USER", "VeqtaDev")
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def gql(query):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        raise SystemExit(body["errors"])
    return body["data"]["user"]


def fetch():
    return gql(f'{{user(login:"{USER}"){{contributionsCollection{{contributionCalendar{{totalContributions '
               'weeks{contributionDays{date contributionCount contributionLevel}}}}}}')["contributionsCollection"]["contributionCalendar"]


STYLE = """
.w{transform-box:fill-box;transform-origin:50% 100%;animation:in .7s cubic-bezier(.3,1.35,.5,1) backwards}@keyframes in{from{transform:scaleY(.55)}}
.t{animation:t 2.4s ease-in-out infinite}@keyframes t{50%{opacity:.25}}
@media(prefers-reduced-motion:reduce){.w,.t{animation:none}}
"""


def activity(cal, small):
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    total, active = cal["totalContributions"], sum(d["contributionCount"] > 0 for d in days)
    best = max(days, key=lambda d: d["contributionCount"])
    best_day = dt.date.fromisoformat(best["date"])
    W, pad = (400, 16) if small else (846, 20)
    left, pitch, cell = pad + (24 if small else 28), (14.6 if small else 14.2), (11.6 if small else 11.4)
    room = W - 2 * left
    weeks = cal["weeks"][-int((room + pitch - cell) // pitch):]
    gx = left + (room - (len(weeks) * pitch - pitch + cell)) / 2
    facts = [(f"{best['contributionCount']:,}", f"best day, {best_day.strftime('%b')} {best_day.day}"), (f"{active}", "active days")]
    b = [T("semi", "Last 12 months", 17, left, pad + 42, opacity=".8")[0]]
    if small:
        b += [T("bold", f"{total:,}", 52, left, pad + 96, tracking=-1.4)[0], T("med", "contributions", 18, left, pad + 124)[0]]
        for i, (v, name) in enumerate(facts):
            b += [T("bold", v, 27, left + i * 166, pad + 172, tracking=-.5)[0], T("med", name, 15.5, left + i * 166, pad + 194)[0]]
        gy = pad + 244
    else:
        d, w = T("bold", f"{total:,}", 56, left, pad + 98, tracking=-1.5)
        b += [d, T("med", "contributions", 19, left + w + 12, pad + 98)[0]]
        x = W - left
        for v, name in facts:
            nw = max(measure("bold", v, 30, -.5), measure("med", name, 16))
            b += [T("bold", v, 30, x - nw, pad + 76, tracking=-.5)[0], T("med", name, 16, x - nw, pad + 99)[0]]
            x -= nw + 34
        gy = pad + 152
    month, last_x = None, -99
    for i, week in enumerate(weeks):
        x, first = gx + i * pitch, dt.date.fromisoformat(week["contributionDays"][0]["date"])
        # Un mois à cheval sur le bord se tait, pour ne pas toucher son voisin.
        if first.month != month:
            month = first.month
            if (i or first.day <= 7) and x - last_x > 30 and i < len(weeks) - 1:
                last_x = x
                b.append(T("med", MONTHS[month - 1], 14, x, gy - 11)[0])
        cells = []
        for day in week["contributionDays"]:
            y = gy + (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7 * pitch
            box = f'x="{num(x)}" y="{num(y)}" width="{cell}" height="{cell}" rx="3.6"'
            cells.append(f'<rect {box} fill="{LEVELS[LEVEL[day["contributionLevel"]]]}"/>')
            if day is days[-1]:
                cells.append(f'<rect class="t" {box} fill="none" stroke="#fff" stroke-width="2"/>')
        b.append(f'<g class="w" style="animation-delay:{.15 + i * .018:.2f}s">{"".join(cells)}</g>')
    H = round(gy + 7 * pitch + 24 + pad)
    clouds = [(70, 40, 400), (-120, H - 150, 380)] if small else [(430, 6, 520), (-90, H - 170, 430)]
    return sky(W, H, 34 if small else 40, clouds, (pad, pad, W - 2 * pad, H - 2 * pad, 24 if small else 34), "".join(b),
               f"{total:,} contributions in the last 12 months, {active} active days, best day {best['contributionCount']:,} on {best_day.strftime('%B')} {best_day.day}", STYLE)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    cal = fetch()
    for name, small in (("activity.svg", False), ("activity-small.svg", True)):
        content = activity(cal, small)
        open(os.path.join(out, name), "w", encoding="utf-8").write(content)
        print(f"{name:20} {len(content) / 1024:6.1f} KB")
