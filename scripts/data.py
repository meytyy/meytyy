"""Public data only. Keep independent, compact last-good snapshots."""

import json
import os
import re
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf8"))
LOC = CFG["location"]
USER = CFG["user"]
ZONE = ZoneInfo(LOC["timezone"])
CACHE = ROOT / "data"


def request(path, **params):
    github = path.startswith("/")
    url = (
        ("https://api.github.com" + path if github else path) + "?" + urlencode(params)
    )
    headers = {"User-Agent": "profile-room"}
    if github and os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request(url, headers=headers), timeout=20) as response:
        return json.load(response)


def weather():
    fields = (
        "temperature_2m,weather_code,cloud_cover,precipitation,wind_speed_10m,is_day"
    )
    raw = request(
        "https://api.open-meteo.com/v1/forecast",
        **{k: v for k, v in LOC.items() if k != "city"},
        current=fields,
        daily="sunrise,sunset",
        forecast_days=1,
    )
    result = {k: raw["current"][k] for k in fields.split(",")}
    result.update({k: raw["daily"][k][0][-5:] for k in ["sunrise", "sunset"]})
    if not all(isinstance(result[k], (float, int)) for k in fields.split(",")):
        raise ValueError("missing weather")
    return result


def pages(url, **kw):
    for page in range(1, 101):
        batch = request(url, page=page, per_page=100, **kw)
        yield from batch
        if len(batch) < 100:
            return
    raise ValueError("pagination limit exceeded")


def public(r):
    return (
        r.get("private") is False
        and r.get("visibility") == "public"
        and r["owner"]["login"].lower() == USER.lower()
    )


def human(c, repo):
    author = c.get("author") or {}
    title = c["commit"]["message"].strip().splitlines()
    if (
        not title
        or author.get("type") != "User"
        or author["login"].lower() != USER.lower()
    ):
        return False
    if repo.lower() == USER.lower():
        return False
    return not re.search(
        r"\[bot\]|\[skip ci\]|(?:update|generate|refresh).*?(?:profile|readme|snake)",
        title[0],
        re.IGNORECASE,
    )


def github():
    repos = [r for r in pages("/users/" + USER + "/repos", type="owner") if public(r)]
    if not repos:
        raise ValueError("no public repositories")
    projects = {}
    sizes = Counter()
    log = []
    days = Counter()
    start = datetime.now(ZONE).date() - timedelta(days=364)
    since = (
        datetime.combine(start, datetime.min.time(), tzinfo=ZONE)
        .astimezone(UTC)
        .isoformat()
    )
    for r in repos:
        name = r["name"]
        base = f"/repos/{USER}/{name}"
        projects[name] = [r["language"], r["stargazers_count"]]
        if r["fork"] or not r["size"] or name.lower() == USER.lower():
            continue
        sizes.update(request(base + "/languages"))
        for c in pages(base + "/commits", author=USER, since=since):
            if not human(c, name):
                continue
            info = c["commit"]
            date = datetime.fromisoformat(info["committer"]["date"]).astimezone(ZONE)
            if not start <= date.date() <= start + timedelta(days=364):
                continue
            days[date.date().isoformat()] += 1
            title = " ".join(info["message"].strip().splitlines()[0].split())
            log.append((date.timestamp(), name, title[:90]))
    return {
        "projects": projects,
        "languages": dict(sizes.most_common(10)),
        "log": [x[1:] for x in sorted(log, reverse=True)[:6]],
        "days": dict(sorted(days.items())),
        "start": str(start),
    }


def pulls():
    raw = request("/search/issues", q=f"is:pr is:public author:{USER}", per_page=1)
    if raw["incomplete_results"]:
        raise ValueError("incomplete search")
    return raw["total_count"]


def snapshot(key, fetch, offline=False):
    path = CACHE / (key + ".json")
    scope = LOC if key == "weather" else [USER, LOC["timezone"]]
    if not offline:
        try:
            data = fetch()
        except (OSError, ValueError, TypeError, KeyError, IndexError) as e:
            print(
                key,
                "unavailable:",
                type(e).__name__,
                getattr(e, "code", ""),
                "- trying cache",
            )
        else:
            CACHE.mkdir(exist_ok=True)
            path.write_text(
                json.dumps({"scope": scope, "data": data}, ensure_ascii=False, indent=2)
                + "\n",
                encoding="utf8",
            )
            return data
    if path.exists():
        cached = json.loads(path.read_text(encoding="utf8"))
        if cached["scope"] == scope:
            return cached["data"]
    raise RuntimeError("No matching " + key + " snapshot")


if __name__ == "__main__":
    for k, f in [("weather", weather), ("github", github), ("pulls", pulls)]:
        try:
            print(str(snapshot(k, f))[:700])
        except RuntimeError as e:
            print(e)
