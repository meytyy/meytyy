import base64
import io
import math
import random
import re
from html import escape

from PIL import Image
from window import fade, motion, scene

from data import ROOT

COLORS = {
    "Rust": "dea584",
    "TypeScript": "3178c6",
    "CSS": "663399",
    "Python": "3572a5",
    "Swift": "f05138",
    "PowerShell": "5391fe",
    "Shell": "89e051",
    "JavaScript": "f1e05a",
    "HTML": "e34c26",
    "Tree-sitter Query": "8c74c1",
    "C++": "f34b7d",
    "Go": "00add8",
}


def background():
    with Image.open(ROOT / "art/studio.png") as im:
        buf = io.BytesIO()
        im.convert("RGB").resize((600, 300), Image.Resampling.BOX).quantize(256).save(
            buf, format="PNG", optimize=True
        )
    return (
        '<image width="600" height="300" style="image-rendering:pixelated" href="data:image/png;base64,'
        + base64.b64encode(buf.getvalue()).decode()
        + '"/>'
    )


def shelf(languages):
    s = ""
    x = 448
    for i, (lang, n) in enumerate(list(languages.items())[:8]):
        if i == 5:
            x = 540
        ratio = (n / max(languages.values())) ** 0.32
        h = 16 + round(14 * ratio)
        w = 7 + round(5 * ratio)
        color = COLORS.get(lang, "57bda8")
        s += f'<g transform="translate({x} {66 - h})"><title>{escape(lang)} · {n:,} bytes</title><rect width="{w}" height="{h}" fill="#{color}" stroke="#100e25"/><path fill="#fff" opacity=".28" d="M1 1h1v{h - 2}H1zM1 1h{w - 2}v1H1z"/><path fill="#160d31" opacity=".46" d="M{w - 2} 1h2v{h - 1}h-2zM0 {h - 3}h{w}v3H0z"/><path fill="#ffebba" d="M1 4h{w - 2}v1H1zM1 {h - 5}h{w - 2}v1H1zM2 7h{w - 4}v{1 + i % 3}H2z"/></g>'
        x += w + 1
    return s


def clock(t):
    hands = ""
    for angle, length, width in [
        ((t.hour % 12 + t.minute / 60) * 30, 12, 2),
        (t.minute * 6, 18, 1.4),
    ]:
        a = math.radians(angle)
        hands += f'<path stroke="#321835" stroke-width="{width}" d="M0 0L{length * math.sin(a):.2f} {-length * math.cos(a):.2f}"/>'
    return (
        '<g transform="translate(516.5 32.5)" shape-rendering="geometricPrecision">'
        + hands
        + f'<path stroke="#bc452f" stroke-width=".8" d="M0 4V-19"><animateTransform attributeName="transform" type="rotate" from="{t.second * 6}" to="{360 + t.second * 6}" dur="60s" repeatCount="indefinite"/></path><circle r="1.6" fill="#772f31"/></g>'
    )


def clean(s, limit):
    s = re.sub(
        "[^\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]|[\u202a-\u202e\u2066-\u2069]",
        "",
        s,
    )
    return escape(s if len(s) <= limit else s[: limit - 1].rstrip() + "…")


def screen(log):
    s = '<g font-family="monospace" font-size="8" font-weight="bold" fill="#acf9df" clip-path="url(#screen)"><clipPath id="screen"><rect x="208" y="67" width="183" height="79"/></clipPath><text x="210" y="76" fill="#70e9ff">$ git log --oneline</text>'
    for i, (repo, title) in enumerate(log):
        s += f'<text x="210" y="{86 + 9 * i}"><tspan fill="#71d3ff">{clean(repo, 12)}:</tspan> {clean(title, 35 - min(12, len(repo)))}</text>'
    return (
        s
        + f'<path d="M210 {81 + 9 * len(log)}h5v6h-5z">{fade("1;1;0;0;1", 1.4)}</path></g>'
    )


def cat():
    return (
        """<g transform="translate(468 238)">
<ellipse cx="33" cy="35" rx="41" ry="5" fill="#290f24" opacity=".75"/>
<g stroke-linejoin="round" stroke="#441828" stroke-width="1.6">
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -1;0 0" dur="3.8s" repeatCount="indefinite"/>
<path fill="#ea692d" d="M14 30V19h5v-5h5v-4h7V8h16v2h7v3h5v4h4v5h2v9h-5v3H19z"/>
<path stroke="none" fill="#ffb54d" d="M19 20v-5h6v-4h7V9h15v2h6v3h5v3H47v-2H36v2H26v3z"/>
<path stroke="none" fill="#b33d25" d="M32 9h4v7h-2v-3h-2zM41 9h4v4h-2v5h-2zM51 12h3v5h-3v3h-2v-5h2zM61 19v4H50v-2h6v-2z"/>
</g>
<path fill="#f58a39" d="M2 25V12l8 4h9l9-5v13h2v6h-4v3H6v-2H2z"/>
<path fill="#ff9b44" d="M2 20V9l9 8" ><animateTransform attributeName="transform" type="rotate" values="0 3 19;0 3 19;-14 3 19;0 3 19;0 3 19" keyTimes="0;.7;.72;.75;1" dur="13s" repeatCount="indefinite"/></path>
<path fill="#ffbd62" stroke="none" d="M5 15v-2l4 4H5zM22 17l5-4v5h-5zM7 19h15v2H7z"/>
<path fill="#b83e22" stroke="none" d="M11 16h2v4h-2zM16 16h2v5h-2zM2 22h5v2H2zM24 21h4v2h-4z"/>
<path fill="#ffdf9e" stroke="none" d="M4 27h6v-2h9v2h8v4h-4v2H7v-2H4z"/>
<path fill="none" d="M7 24v1h4v-1m6 0v1h4v-1M13 27h3"/>
<path fill="#321328" opacity="0" d="M9 22v3m10-3v3"><animate attributeName="opacity" values="0;1;0;1;0" keyTimes="0;.89;.93;.94;1" calcMode="discrete" dur="24s" repeatCount="indefinite"/></path>
<path fill="#ffdf9e" d="M1 31h11v4H0zM17 31h11v4H16z"/>
<g><animateTransform attributeName="transform" type="rotate" values="0 60 28;0 60 28;6 60 28;0 60 28" dur="7s" repeatCount="indefinite"/>
<path fill="#ee762d" d="M64 24h2v7h-3v3H31v-2h-3v-5h4v-2h23v-2h9z"/>
<path fill="#b63e28" stroke="none" d="M42 26h4v7h-4zM51 26h4v7h-4zM59 24h3v7h-3z"/>
<path fill="#ffe0a0" stroke="none" d="M30 28h3v-2h6v7h-7v-2h-2z"/></g></g>"""
        + "".join(
            f'<path fill="#ffeacd" opacity="0" d="M0 0h6v2H4v2H2v2h4v2H0V5h2V3h2V2H0z">{motion("8 0;0 -12;5 -24", 5, i)}{fade("0;1;.8;0", 5, i)}</path>'
            for i in [0, 2.5]
        )
        + "</g>"
    )


def render(bg, w, sky, p, now, g):
    day = p in ("morning", "afternoon", "sunrise", "sunset")
    s = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="600" viewBox="0 0 600 300" shape-rendering="crispEdges"><title>MEYTYY · '
        + p
        + " · "
        + sky
        + "</title>"
        + bg
        + scene(w, sky, p)
    )
    tint = {
        "morning": "ffe3af",
        "afternoon": "b4e7ff",
        "sunrise": "ff9574",
        "sunset": "ff7947",
        "evening": "a794ff",
        "night": "514aff",
    }[p]
    if day:
        s += f'<path fill="#{tint}" opacity=".13" d="M0 0h600v300H0z"/>'
        strength = ".035" if sky not in ("clear", "partly-cloudy") else ".085"
        for x in (20, 79):
            s += f'<path fill="#{tint}" opacity="{strength}" d="M{x} 140h52l170 160h-52z"/>'
    s += shelf(g["languages"]) + clock(now) + screen(g["log"]) + cat()
    for x, y, r, color, alpha in [
        (420, 148, 39, "ffb835", 0.05 if day else 0.15),
        (300, 105, 102, "55eaff", 0.035),
        (468, 134, 7, "9b7eff", 0.3),
    ]:
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#{color}" opacity="{alpha}">{fade(f"{alpha};{alpha * 0.6};{alpha}", 5 + x % 4)}</circle>'
    for i in range(3):
        s += (
            '<path d="M186 152v-2h-1v-2h2v-2" stroke="#ffe3bc" fill="none" opacity="0">'
            + motion("0 0;2 -5;-1 -10;1 -17", 4.5, i * 1.5)
            + fade("0;.55;.26;0", 4.5, i * 1.5)
            + "</path>"
        )
    s += (
        '<path fill="#87fff4" d="M478 160h2v1h-2z">'
        + fade("1;0;1;0;0", 0.93)
        + "</path>"
    )
    rng = random.Random(7)
    for i in range(16):
        s += (
            f'<path fill="#fff2aa" opacity="0" d="M{rng.randrange(130, 550)} {rng.randrange(90, 240)}h1v1h-1z">'
            + motion("0 0;4 -6;2 -14", 8 + i, i * 3)
            + fade("0;.48;0", 8 + i, i * 3)
            + "</path>"
        )
    s += '<g transform="translate(575 98)"><g><animateTransform attributeName="transform" type="rotate" values="-6;6;-6" dur="6.8s" repeatCount="indefinite"/><path fill="#69812d" d="M0 0v9h-2v5h-3v-5h3V0zM0 5h4v5H1z"/><path fill="#bfd249" d="M1 5h3v2H1zM-5 9h2v2h-2z"/></g></g>'
    return s + "</svg>"
