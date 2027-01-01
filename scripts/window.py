"""The bay viewed through four panes, in local window coordinates."""

from html import escape
from random import Random

from data import LOC

PALETTES = {
    "sunrise": "795aab da7d9e ffc98a 775584 463669 916a99",
    "morning": "478dd9 73c9ec ffe2ab 6387b5 3f6087 409eca",
    "afternoon": "366ad1 61acf4 bde8fb 5276b5 364c85 287eb0",
    "sunset": "5b459c d85e88 ffad61 804b78 422957 a55074",
    "evening": "292760 654aa2 f38983 413776 231e4a 453986",
    "night": "0d123c 222765 5955ab 292c68 151938 232857",
}
WEATHERS = [
    "clear",
    "partly-cloudy",
    "overcast",
    "rain",
    "heavy-rain",
    "thunderstorm",
    "fog",
    "snow",
]


def condition(w):
    c = w["weather_code"]
    if c >= 95:
        return "thunderstorm"
    if c in (45, 48):
        return "fog"
    if 71 <= c <= 77 or c in (85, 86):
        return "snow"
    if c in (65, 67, 82) or w["precipitation"] >= 5:
        return "heavy-rain"
    if c >= 51 or w["precipitation"] > 0:
        return "rain"
    if c == 3 or w["cloud_cover"] >= 90:
        return "overcast"
    return "partly-cloudy" if c or w["cloud_cover"] > 20 else "clear"


def minutes(t):
    h, m = map(int, t.split(":"))
    return 60 * h + m


def phase(now, w):
    t = now.hour * 60 + now.minute
    rise, setting = map(minutes, [w["sunrise"], w["sunset"]])
    if t < rise - 35 or t >= setting + 100:
        return "night"
    if t < rise + 35:
        return "sunrise"
    if t < 720:
        return "morning"
    if t < setting - 40:
        return "afternoon"
    return "sunset" if t < setting + 30 else "evening"


def motion(values, d, delay=0):
    return f'<animateTransform attributeName="transform" type="translate" values="{values}" dur="{d}s" begin="-{delay}s" repeatCount="indefinite"/>'


def fade(values, d, delay=0):
    return f'<animate attributeName="opacity" values="{values}" dur="{d}s" begin="-{delay}s" repeatCount="indefinite"/>'


def scene(w, sky, p):
    rng = Random(38)
    a, b, c, far, near, water = PALETTES[p].split()
    dark = p in ("night", "evening")
    rainy = sky in ("rain", "heavy-rain", "thunderstorm")
    obscured = sky not in ("partly-cloudy", "clear")
    s = f'<defs><clipPath id="panes"><path d="M20 25h53v56H20zM79 25h52v56H79zM20 87h53v54H20zM79 87h52v45h-3v-3h-20v2h-4v6h3v4H79z"/></clipPath></defs><g clip-path="url(#panes)"><title>{escape(LOC["city"])} · {sky} · {w["temperature_2m"]} °C</title><g transform="translate(20 25)">'
    for i, col in enumerate([a, b, c, water]):
        y = [0, 27, 49, 91][i]
        s += f'<path fill="#{col}" d="M0 {y}h111v{[27, 22, 42, 26][i]}H0z"/>'
        if i in (1, 2):
            for j in range(3):
                s += f'<path fill="#{col}" opacity="{0.25 * (3 - j)}" d="M0 {y - 4 * (j + 1)}h111v4H0z"/>'
    if not obscured:
        if dark:
            for i in range(36):
                x, y = rng.randrange(110), rng.randrange(53)
                s += f'<path d="M{x} {y}h1v1h-1z" fill="#fffad9">{fade("1;.2;1", 3 + i % 5, i)}</path>'
            s += (
                '<path stroke="#fff" d="M0 0l11 -5">'
                + '<animateTransform attributeName="transform" type="translate" values="90 5;55 23;55 23" keyTimes="0;.03;1" dur="22s" repeatCount="indefinite"/>'
                + '<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;.012;.03;1" dur="22s" repeatCount="indefinite"/></path>'
            )
        x, y = (84, 20) if dark else (28, 44 if p in ("sunrise", "sunset") else 21)
        s += f'<g transform="translate({x} {y})" fill="#fff5c5"><circle r="15" opacity=".12">{fade(".09;.19;.09", 8)}</circle><path d="M-4 -8h8v2h2v2h2v8h-2v2h-2v2h-8v-2h-2v-2h-2v-8h2v-2h2z"/>'
        if dark:
            s += '<path fill="#d8cdec" d="M-5 0h3v3h-3zM1 4h2v2H1zM3 -5h2v2H3z"/>'
        s += "</g>"
    if sky != "clear":
        for i in range(3 if not obscured else 10):
            y = 5 + i * 5
            speed = round(120 / (1 + w["wind_speed_10m"] / 18) + i * 3, 1)
            s += f'<g fill="#{b if dark else "fff8df"}" opacity=".65">{motion(f"-52 {y};112 {y}", speed, 17 + i * 29)}<path d="M0 8h6V5h8V2h5V0h10v3h5v3h11v2h6v2H0z"/></g>'
    for col, heights in [
        (far, [55, 49, 46, 43, 48, 53, 51, 58, 64, 59, 53, 49, 52, 57, 54, 47]),
        (near, [57, 60, 64, 62, 66, 72, 76, 79, 78, 74, 70, 67, 63, 62, 60, 56]),
    ]:
        path = "M0 95"
        for x in range(0, 112, 2):
            i = x // 8
            y = round(
                heights[i] + (heights[i + 1] - heights[i]) * (x % 8) / 8
            ) + rng.randrange(2)
            path += f"H{x}V{y}h2"
        s += f'<path fill="#{col}" d="{path}V91H0z"/>'
    for x in range(0, 111, 4):
        y = rng.randint(77, 87)
        s += f'<path fill="#{a if dark else far}" d="M{x} 91V{y}h4V91z"/>'
        for j in range(y + 1, 90, 3):
            if rng.random() < 0.6:
                s += f'<path fill="#{"ffd990" if dark else "c7d4ef"}" d="M{x + 1} {j}h2v1h-2z"/>'
    for i in range(54):
        x, y = rng.randrange(110), rng.randrange(91, 116)
        s += f'<path opacity=".6" fill="#{"ffb579" if dark and i % 4 == 0 else b}" d="M{x} {y}h{rng.randrange(2, 8)}v1H{x}z"/>'
    if obscured:
        color = "a3bbd1" if sky in ("fog", "snow") else "414963"
        s += f'<path fill="#{color}" opacity="{0.72 if sky == "fog" else 0.45}" d="M0 0h112v120H0z"/>'
    if sky == "thunderstorm":
        s += '<path fill="white" opacity="0" d="M0 0h112v120H0z"><animate attributeName="opacity" values="0;.35;0;0" keyTimes="0;.01;.04;1" dur="12s" repeatCount="indefinite"/></path>'
    if rainy or sky == "snow":
        for i in range(4):
            d = ""
            for j in range(16 if sky in ("rain", "snow") else 40):
                x, y = rng.randrange(128), rng.randrange(120)
                for k in (0, -120):
                    d += f"M{x + (15 if rainy and k else 0)} {y + k}" + (
                        "l-1 5" if rainy else "h1v1h-1z"
                    )
            s += (
                f'<path d="{d}" opacity=".62" '
                + ('stroke="#afd6ff" stroke-width=".65"' if rainy else 'fill="white"')
                + ">"
                + motion(
                    "0 0;-15 120" if rainy else "0 0;-6 60;0 120",
                    round(0.7 + 0.14 * i, 2) if rainy else 6 + i,
                )
                + "</path>"
            )
    return s + "</g></g>"
