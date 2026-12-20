#!/usr/bin/env python3
"""Draws pet-light.svg and pet-dark.svg: a pixel axolotl that pops up, says hi,
puts on its glasses to tell what I do, then eats this week's contributions.

Data comes from GitHub's GraphQL contribution calendar. Needs GITHUB_TOKEN;
GITHUB_LOGIN defaults to ismaelosuna7824. Standard library only.
"""
import datetime
import json
import os
import urllib.request

LOGIN = os.environ.get("GITHUB_LOGIN", "ismaelosuna7824")
NAME = "ismael"
TAGLINE = "full-stack dev · go, typescript, py"
OUT = os.path.dirname(os.path.abspath(__file__))

W, H = 830, 330
LOOP = 12.0  # seconds
PX = 7  # one axolotl pixel

# The axolotl, 24 x 15 pixels. G gill, g light gill, B body, b belly,
# E eye, W eye shine, C blush, M mouth.
AXOLOTL = [
    ".G....................G.",
    "GgG..BBBBBBBBBBBBBB..GgG",
    ".GgGBBBBBBBBBBBBBBBBGgG.",
    "GGgBBBBBBBBBBBBBBBBBBgGG",
    ".GgBBBBBBBBBBBBBBBBBBgG.",
    "GgGBBBWEBBBBBBBBWEBBBGgG",
    ".G.BBBEEBBBBBBBBEEBBB.G.",
    "...BCCBBBBBMMBBBBBCCB...",
    "...BBBBBBBBBBBBBBBBBB...",
    "....BBBBBBBBBBBBBBBB....",
    ".....BBbbbbbbbbbbBB.....",
    "....BBBbbbbbbbbbbBBB....",
    "...BB.BbbbbbbbbbbB.BB...",
    "......BBBBBBBBBBBB......",
    "......BB........BB......",
]
PET = {"G": "#E8779F", "g": "#F49DBC", "B": "#F9B6CE", "b": "#FCD9E5", "E": "#2B2130",
       "W": "#FFFFFF", "C": "#F28AA8", "M": "#9E3F5E"}

THEMES = {
    "light": {"card": "#FFF7FA", "border": "#F6D5E2", "text": "#4A3A44", "muted": "#9B8592",
              "bubble": "#FFFFFF", "bubbleBorder": "#F2BFD3",
              "snack": ["#EFE6EA", "#C6EBC9", "#8FD69A", "#52B866", "#2E8B45"]},
    "dark": {"card": "#1B1520", "border": "#3A2A39", "text": "#F4E6EE", "muted": "#A8939F",
             "bubble": "#2A1F2C", "bubbleBorder": "#6B3E57",
             "snack": ["#2D2530", "#1F4D2E", "#2B7340", "#3FA05A", "#6BD283"]},
}

PET_X, PET_Y = 470, 166  # top-left of the axolotl at rest
MOUTH = (PET_X + 12 * PX, PET_Y + 8 * PX)
SNACK_X, SNACK_Y, SNACK = 70, 228, 30


def contributions():
    query = """query($login: String!) { user(login: $login) { contributionsCollection {
        contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }"""
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        weeks = json.load(response)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    today = datetime.date.today().isoformat()
    return [day for day in days if day["date"] <= today]


def streak(days):
    counts = [day["contributionCount"] for day in days]
    if counts and counts[-1] == 0:
        counts = counts[:-1]  # today isn't over yet
    run = 0
    for count in reversed(counts):
        if count == 0:
            break
        run += 1
    return run


def level(count, top):
    if count == 0:
        return 0
    return min(4, 1 + int(3 * count / max(top, 1)))


def pixels(art, colors, cls=""):
    out = []
    for y, row in enumerate(art):
        for x, key in enumerate(row):
            if key in colors:
                out.append(f'<rect x="{x * PX}" y="{y * PX}" width="{PX}" height="{PX}" fill="{colors[key]}"/>')
    return f'<g class="{cls}">{"".join(out)}</g>' if cls else "".join(out)


def pct(seconds):
    return f"{100 * seconds / LOOP:.2f}%"


def bubble(text, cls, theme):
    width = int(len(text) * 10.4) + 36
    x = MOUTH[0] - width // 2 + 20
    y = PET_Y - 70
    tail = MOUTH[0] - 6
    return (f'<g class="{cls}"><rect x="{x}" y="{y}" width="{width}" height="40" rx="12" '
            f'fill="{theme["bubble"]}" stroke="{theme["bubbleBorder"]}" stroke-width="2"/>'
            f'<path d="M{tail} {y + 39} l8 12 l8 -12" fill="{theme["bubble"]}" stroke="{theme["bubbleBorder"]}" '
            f'stroke-width="2" stroke-linejoin="round"/>'
            f'<rect x="{tail + 1}" y="{y + 36}" width="14" height="4" fill="{theme["bubble"]}"/>'
            f'<text x="{x + width / 2}" y="{y + 26}" text-anchor="middle" class="t">{text}</text></g>')


def svg(theme, week, total, run):
    top = max((day["contributionCount"] for day in week), default=0)
    eat_start, eat_step, eat_move = 6.2, 0.55, 0.45
    css = [
        "text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}",
        f".t{{font-size:17px;fill:{theme['text']}}}",
        f".s{{font-size:13px;fill:{theme['muted']}}}",
        f".pet{{animation:rise {LOOP}s infinite}}",
        f"@keyframes rise{{0%{{transform:translateY(170px)}}{pct(0.9)}{{transform:translateY(0)}}"
        f"{pct(1.1)}{{transform:translateY(6px)}}{pct(1.3)}{{transform:translateY(0)}}"
        f"{pct(11.2)}{{transform:translateY(0)}}100%{{transform:translateY(170px)}}}}",
        # two waves of hello
        f".wave{{animation:wave {LOOP}s infinite;opacity:0}}",
        f".rest{{animation:rest {LOOP}s infinite}}",
        "@keyframes wave{" + "".join(
            f"{pct(1.2 + i * 0.5)}{{opacity:1}}{pct(1.45 + i * 0.5)}{{opacity:0}}" for i in range(5)) + "}",
        "@keyframes rest{" + "".join(
            f"{pct(1.2 + i * 0.5)}{{opacity:0}}{pct(1.45 + i * 0.5)}{{opacity:1}}" for i in range(5)) + "}",
        f".b1{{opacity:0;animation:b1 {LOOP}s infinite}}",
        f"@keyframes b1{{{pct(1.1)}{{opacity:0}}{pct(1.3)}{{opacity:1}}{pct(3.6)}{{opacity:1}}{pct(3.8)}{{opacity:0}}}}",
        f".b2{{opacity:0;animation:b2 {LOOP}s infinite}}",
        f"@keyframes b2{{{pct(4.3)}{{opacity:0}}{pct(4.5)}{{opacity:1}}{pct(6.0)}{{opacity:1}}{pct(6.2)}{{opacity:0}}}}",
        f".b3{{opacity:0;animation:b3 {LOOP}s infinite}}",
        f"@keyframes b3{{{pct(10.0)}{{opacity:0}}{pct(10.2)}{{opacity:1}}{pct(11.1)}{{opacity:1}}{pct(11.3)}{{opacity:0}}}}",
        f".glasses{{opacity:0;animation:glasses {LOOP}s infinite}}",
        f"@keyframes glasses{{{pct(3.8)}{{opacity:0;transform:translateY(-40px)}}"
        f"{pct(4.2)}{{opacity:1;transform:translateY(0)}}{pct(6.1)}{{opacity:1;transform:translateY(0)}}"
        f"{pct(6.4)}{{opacity:0;transform:translateY(-12px)}}}}",
        f".chomp{{opacity:0;animation:chomp {LOOP}s infinite}}",
        "@keyframes chomp{" + "".join(
            f"{pct(eat_start + 0.3 + i * eat_step)}{{opacity:1}}{pct(eat_start + 0.55 + i * eat_step)}{{opacity:0}}"
            for i in range(len(week))) + "}",
        f".spark{{animation:spark 2.4s infinite ease-in-out}}",
        "@keyframes spark{0%,100%{opacity:.25;transform:scale(.8)}50%{opacity:1;transform:scale(1.1)}}",
    ]

    snacks = []
    for i, day in enumerate(week):
        x, y = SNACK_X + i * (SNACK + 10), SNACK_Y
        dx, dy = MOUTH[0] - x - SNACK / 2, MOUTH[1] - y - SNACK / 2
        start = eat_start + i * eat_step
        css.append(
            f".k{i}{{transform-box:fill-box;transform-origin:center;animation:k{i} {LOOP}s infinite}}"
            f"@keyframes k{i}{{0%,{pct(start)}{{transform:translate(0,0) scale(1);opacity:1}}"
            f"{pct(start + eat_move)}{{transform:translate({dx:.0f}px,{dy:.0f}px) scale(.2);opacity:1}}"
            f"{pct(start + eat_move + 0.01)}{{transform:translate({dx:.0f}px,{dy:.0f}px) scale(0);opacity:0}}"
            f"{pct(11.4)}{{transform:translate(0,0) scale(0);opacity:0}}"
            f"100%{{transform:translate(0,0) scale(1);opacity:1}}}}")
        weekday = datetime.date.fromisoformat(day["date"]).strftime("%a").lower()
        snacks.append(
            f'<rect class="k{i}" x="{x}" y="{y}" width="{SNACK}" height="{SNACK}" rx="7" '
            f'fill="{theme["snack"][level(day["contributionCount"], top)]}"/>'
            f'<text x="{x + SNACK / 2}" y="{y + SNACK + 18}" text-anchor="middle" class="s">{weekday}</text>')

    body = [row[:] for row in AXOLOTL]
    # the right arm (pixels at row 12, cols 19-20) waves: up frame vs rest frame
    arm_rest = '<g class="rest">' + "".join(
        f'<rect x="{x * PX}" y="{12 * PX}" width="{PX}" height="{PX}" fill="{PET["B"]}"/>' for x in (19, 20)) + "</g>"
    arm_up = '<g class="wave">' + "".join(
        f'<rect x="{x * PX}" y="{y * PX}" width="{PX}" height="{PX}" fill="{PET["B"]}"/>'
        for x, y in ((20, 11), (21, 10), (22, 9))) + "</g>"
    body[12] = body[12][:19] + ".." + body[12][21:]
    mouth_open = (f'<rect class="chomp" x="{11 * PX}" y="{7 * PX}" width="{2 * PX}" height="{2 * PX}" '
                  f'fill="{PET["M"]}"/>')
    lens = "#2B2130"
    glasses = (f'<g class="glasses">'
               f'<rect x="{5 * PX - 2}" y="{5 * PX - 2}" width="{4 * PX + 4}" height="{3 * PX + 4}" rx="4" '
               f'fill="#FFFFFF" fill-opacity=".25" stroke="{lens}" stroke-width="3"/>'
               f'<rect x="{15 * PX - 2}" y="{5 * PX - 2}" width="{4 * PX + 4}" height="{3 * PX + 4}" rx="4" '
               f'fill="#FFFFFF" fill-opacity=".25" stroke="{lens}" stroke-width="3"/>'
               f'<rect x="{9 * PX + 2}" y="{6 * PX - 1}" width="{6 * PX - 4}" height="3" fill="{lens}"/></g>')
    pet = (f'<g transform="translate({PET_X} {PET_Y})"><g class="pet">'
           f'{pixels(body, PET)}{arm_rest}{arm_up}{mouth_open}{glasses}</g></g>')

    sparkles = "".join(
        f'<g transform="translate({x} {y})"><path class="spark" style="animation-delay:{d}s;transform-box:fill-box;'
        f'transform-origin:center" d="M0 -7 L2 -2 L7 0 L2 2 L0 7 L-2 2 L-7 0 L-2 -2Z" fill="{c}"/></g>'
        for x, y, d, c in ((420, 70, 0, "#F49DBC"), (760, 60, 0.8, "#F9C74F"), (700, 150, 1.6, "#8FD69A"),
                           (380, 190, 1.2, "#9BD0F5")))
    word = "contribution" if total == 1 else "contributions"
    title = (f"a tiny pixel axolotl pops up and says hi, i'm {NAME}, then puts on its glasses for {TAGLINE}. "
             f"it ate {total} {word} this week and is on a {run} day streak")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="{title}"><title>{title}</title><style>{"".join(css)}</style>'
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="{theme["card"]}" '
        f'stroke="{theme["border"]}" stroke-width="2"/>'
        f'<text x="{SNACK_X}" y="70" class="t" style="font-size:22px;font-weight:700">hi, i\'m {NAME} ✿</text>'
        f'<text x="{SNACK_X}" y="98" class="s">{TAGLINE}</text>'
        f'<text x="{SNACK_X}" y="{SNACK_Y - 16}" class="s">this week\'s snacks</text>'
        f'{"".join(snacks)}{sparkles}'
        f'<g shape-rendering="crispEdges">{pet}</g>'
        f'{bubble(f"hi, i&apos;m {NAME}!", "b1", theme)}{bubble(TAGLINE, "b2", theme)}'
        f'{bubble(f"nom nom ♡ {total} this week", "b3", theme)}'
        f'<text x="{SNACK_X}" y="{H - 24}" class="s">ate {total} {word} this week · {run} day streak</text>'
        f'</svg>')


def main():
    days = contributions()
    week, total, run = days[-7:], sum(day["contributionCount"] for day in days[-7:]), streak(days)
    for name, theme in THEMES.items():
        with open(os.path.join(OUT, f"pet-{name}.svg"), "w", encoding="utf-8") as file:
            file.write(svg(theme, week, total, run))
    print(f"week={total} streak={run}")


if __name__ == "__main__":
    main()
