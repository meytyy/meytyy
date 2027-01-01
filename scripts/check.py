"""Run after generation. Add --browser after building a preview."""

import io
import re
import sys
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops
from room import screen
from window import WEATHERS, condition

from data import ROOT, USER, human, public, snapshot


def check():
    readme = (ROOT / "README.md").read_text(encoding="utf8")
    for path in re.findall(r'(?:srcset="|src="|\()\./([^")]+)', readme):
        assert (ROOT / path).is_file(), path
        if path.endswith(".svg"):
            tree = ET.parse(ROOT / path)
            for element in tree.iter():
                assert not element.tag.endswith("script")
                assert (
                    element.get("href", "").startswith(("data:", "#"))
                    or "href" not in element.attrib
                )
    with Image.open(ROOT / "assets/room.png") as im:
        assert im.size == (1200, 600)
        im.verify()
    for code, expected in zip([0, 2, 3, 61, 65, 95, 45, 71], WEATHERS, strict=True):
        assert (
            condition({"weather_code": code, "cloud_cover": 0, "precipitation": 0})
            == expected
        )
    assert not public({"private": True})
    assert not public({"private": False, "visibility": "internal"})
    c = {"author": {"type": "Bot", "login": USER}, "commit": {"message": "sample"}}
    assert not human(c, "sample")
    c["author"]["type"] = "User"
    assert human(c, "sample") and not human(c, USER)
    c["commit"]["message"] = "Update README.md"
    assert not human(c, "sample")
    assert (
        "<script>"
        not in ET.tostring(
            ET.fromstring(screen([("<repo>", '<script>&"\x01')]))
        ).decode()
    )

    def unavailable():
        raise TimeoutError()

    assert snapshot("github", unavailable) == snapshot("github", None, True)
    print("Assets, filters, escaping, weather mapping and cache passed")


def browser():
    from playwright.sync_api import sync_playwright

    out = ROOT / "preview"
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        page = b.new_page(viewport={"width": 940, "height": 1200})
        page.goto((out / "index.html").as_uri())
        assert page.evaluate("Array.from(document.images).every(i=>i.naturalWidth>0)")
        page.screenshot(path=out / "desktop.png", full_page=True)
        for scene in ["10-clear", "22-rain", "0-snow", "18-thunderstorm"]:
            page.select_option("select", scene + ".svg")
            page.evaluate("document.images[0].decode()")

            def frame():
                return Image.open(
                    io.BytesIO(page.locator("#scene").screenshot())
                ).convert("RGB")

            a = frame()
            page.wait_for_timeout(950)
            diff = ImageChops.difference(a, frame())
            assert diff.crop((15, 30, 198, 200)).getbbox(), scene
            assert diff.crop((690, 299, 825, 435)).getbbox(), scene
            assert diff.crop((769, 18, 816, 87)).getbbox(), scene
            a.save(out / (scene + ".png"))
        page.set_viewport_size({"width": 390, "height": 900})
        assert page.evaluate("document.documentElement.scrollWidth<=390")
        page.screenshot(path=out / "mobile.png", full_page=True)
        b.close()
    print("Browser checks passed")


if __name__ == "__main__":
    check()
    if "--browser" in sys.argv:
        browser()
