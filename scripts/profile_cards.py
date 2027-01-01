import xml.etree.ElementTree as ET
from datetime import date, timedelta
from html import escape

MINT = "#79f2ce"
WHITE = "#eef3ff"
GRAY = "#b0bcd8"


def label(x, y, text, size=17, color=GRAY, anchor="start"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}">{escape(str(text))}</text>'


def save(out, name, h, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="940" height="{h}" viewBox="0 0 940 {h}" font-family="monospace"><rect width="940" height="{h}" rx="14" fill="#101529"/>{body}</svg>'
    ET.fromstring(svg)
    (out / (name + ".svg")).write_text(svg, encoding="utf8")


def cards(out, g, pr):
    projects = g["projects"]
    days = g["days"]
    first = date.fromisoformat(g["start"])
    streak = best = 0
    for i in range(365):
        streak = streak + 1 if str(first + timedelta(days=i)) in days else 0
        best = max(best, streak)
    body = ""
    metrics = [
        (sum(days.values()), "commits"),
        (pr, "public PRs"),
        (sum(p[1] for p in projects.values()), "stars"),
        (len(projects), "public repos"),
        (best, "best run (days)"),
    ]
    for i, (value, title) in enumerate(metrics):
        x = 94 + 188 * i
        body += label(x, 49, value, 32, MINT, "middle") + label(
            x, 81, title, 16, GRAY, "middle"
        )
        if i:
            body += f'<path stroke="#303b59" d="M{x - 94} 24v58"/>'
    save(out, "stats", 106, body)
    for key, name, desc, icon in [
        (
            "kern",
            "KERN",
            "Native code editor with Git, a terminal, LSP and an AI side panel.",
            "M12 10v40h8V35l6-6 14 21h10L32 23l14-13H35L20 25V10z",
        ),
        (
            "Pippo",
            "Pippo",
            "Local voice dictation that types directly into any app.",
            "M8 24h6v12H8zM18 14h6v32h-6zM28 6h6v48h-6zM38 18h6v24h-6zM48 25h6v10h-6z",
        ),
    ]:
        tech, stars = projects.get(key, [None, None])
        body = f'<g transform="translate(24 24)"><rect width="62" height="62" rx="12" fill="#22334a"/><path fill="{MINT}" d="{icon}"/></g>'
        body += label(110, 47, name, 26, WHITE) + label(110, 78, desc, 17)
        if tech:
            body += label(908, 46, f"{tech}   ★ {stars}", 18, MINT, "end")
        save(out, key.lower(), 110, body)
    body = label(27, 34, "COMMITS / 365 DAYS", 16, MINT) + label(
        910, 34, f"{first} — {first + timedelta(days=364)}", 16, GRAY, "end"
    )
    for i in range(365):
        t = first + timedelta(days=i)
        n = days.get(str(t), 0)
        color = ["#242e48", "#286960", "#3ba891", "#69dbb1", "#b0ffe0"][
            sum(n >= v for v in [1, 3, 6, 10])
        ]
        x = 26 + (i + first.weekday()) // 7 * 16.8
        y = 53 + t.weekday() * 16
        body += f'<rect x="{x:.1f}" y="{y}" width="14" height="13" rx="2" fill="{color}"><title>{t} · {n}</title></rect>'
    save(out, "activity", 182, body)
    return metrics


def update_readme(path, metrics, log):
    start, end = "<!-- studio:start -->", "<!-- studio:end -->"
    original = path.read_text(encoding="utf8")
    head, rest = original.split(start)
    _, tail = rest.split(end)
    stats = " · ".join(f"{name} <b>{n}</b>" for n, name in metrics)
    # Raw HTML block keeps Markdown syntax in commit subjects inert.
    ellipsis, empty = "…", ""
    items = "\n".join(
        f"<li><code>{escape(repo)}</code> {escape(subject)}{ellipsis if len(subject) == 90 else empty}</li>"
        for repo, subject in log
    )
    updated = f"{head}{start}\n<p>{stats}</p>\n<ul>\n{items}\n</ul>\n{end}{tail}"
    if updated != original:
        path.write_text(updated, encoding="utf8")
