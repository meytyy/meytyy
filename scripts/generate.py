import argparse
import io
import xml.etree.ElementTree as ET
from datetime import datetime, time

from PIL import Image
from playwright.sync_api import sync_playwright
from room import background, render
from window import WEATHERS, condition, phase

from data import ROOT, ZONE, github, pulls, snapshot, weather


def capture(out, gif):
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 600})
        page.goto((out / "room.svg").as_uri())
        page.evaluate("document.documentElement.pauseAnimations()")
        frames = []
        for i in range(48 if gif else 1):
            page.evaluate("t=>document.documentElement.setCurrentTime(t)", i / 8)
            im = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
            if i == 0:
                small = im.quantize(256)
                small.save(out / "room.png", optimize=True)
            if gif:
                frames.append(
                    im.resize((900, 450)).quantize(
                        palette=small, dither=Image.Dither.NONE
                    )
                )
        if gif:
            frames[0].save(
                out / "room.gif",
                save_all=True,
                append_images=frames[1:],
                duration=125,
                loop=0,
                optimize=True,
            )
        browser.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--weather", choices=WEATHERS)
    parser.add_argument("--time", type=time.fromisoformat)
    parser.add_argument("--gif", action="store_true")
    args = parser.parse_args()
    if (args.weather or args.time or args.gif) and not args.preview:
        parser.error("Overrides require --preview")
    out = ROOT / ("preview" if args.preview else "assets")
    out.mkdir(exist_ok=True)
    offline = args.offline or args.preview
    w = snapshot("weather", weather, offline)
    g = snapshot("github", github, offline)
    pr = snapshot("pulls", pulls, offline)
    now = datetime.now(ZONE).replace(second=0, microsecond=0)
    if args.time:
        now = datetime.combine(now.date(), args.time, ZONE)
    sky = args.weather or condition(w)
    bg = background()
    svg = render(bg, w, sky, phase(now, w), now, g)
    ET.fromstring(svg)
    (out / "room.svg").write_text(svg, encoding="utf8")
    capture(out, args.gif)
    from profile_cards import cards, update_readme

    metrics = cards(out, g, pr)
    if not args.preview:
        update_readme(ROOT / "README.md", metrics, g["log"])
    if args.preview:
        options = ""
        for h in [0, 8, 10, 14, 18, 19, 22]:
            t = now.replace(hour=h, minute=0)
            for kind in WEATHERS:
                filename = f"{h}-{kind}.svg"
                sample = render(bg, w, kind, phase(t, w), t, g)
                ET.fromstring(sample)
                (out / filename).write_text(sample, encoding="utf8")
                options += f'<option value="{filename}">{h:02}:00 · {phase(t, w)} · {kind}</option>'
        (out / "index.html").write_text(
            f"""<!doctype html><meta charset=utf-8><title>Studio preview</title>
<style>body{{max-width:1200px;background:#101020;color:#abffda;margin:auto;padding:1em;font:16px monospace}}img{{display:block;width:100%;margin:1em auto}}select{{padding:.6em}}</style>
<label>Scene <select onchange="document.getElementById('scene').src=this.value"><option value="room.svg">Requested scene</option>{options}</select></label>
<img id="scene" src="room.svg"><img src="stats.svg"><img src="kern.svg"><img src="pippo.svg"><img src="activity.svg">""",
            encoding="utf8",
        )
    print(out, sky, phase(now, w))


if __name__ == "__main__":
    main()
