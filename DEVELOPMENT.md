# Inside the studio

Use Python 3.12 or newer. From the repository root, create a virtual environment with `python -m venv .venv`. Activate it with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in Bash.

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium --only-shell
python scripts/generate.py
python scripts/check.py
```

On Linux, add `--with-deps` to the browser installation command if system libraries are missing. The generator uses Chromium to render the PNG. The README itself needs no scripts or external fonts.

## Preview locally

```sh
python scripts/generate.py --preview --weather rain --time 22:00 --gif
python scripts/check.py --browser
```

Open [preview/index.html](preview/index.html) locally. Its selector switches among 56 combinations. Use any local HH:MM value on the command line. Weather choices are `clear`, `partly-cloudy`, `overcast`, `rain`, `heavy-rain`, `thunderstorm`, `fog` and `snow`. Preview mode reads the saved data and writes only to the ignored preview folder. The optional GIF samples six seconds at eight frames per second. Long animations restart at the GIF boundary. The SVG runs the full loops independently.

## Data and coverage

Change the city, coordinates and IANA timezone together in config.json. Run the online generator after a move. Local sunrise and sunset come from [Open-Meteo](https://open-meteo.com/). The clock shows the generation minute. The animated second hand starts at image load. Scheduled jobs and GitHub image caching can delay updates.

The generator uses public GitHub REST endpoints. An optional GITHUB_TOKEN environment variable increases the local rate limit. Never put tokens in configuration files. The three files in data/ save successful responses reduced to the fields used here. A failed request reuses the corresponding snapshot for the same configuration. With no matching snapshot the run stops before publishing. Use `--offline` to rebuild production images entirely from saved data.

- The monitor shows up to six commit subjects from the same data as the heatmap. Commits are attributed to the configured account on owned public non-fork default branches, excluding the profile repository, bots and common automated updates. The window covers 365 local calendar days by committer timestamp. Each heatmap column runs Monday through Sunday. The longest run counts consecutive days with at least one included commit.
- Stars and repository totals include all owned public repositories. The PR total comes from public issue search across repositories. The eight largest languages by bytes across eligible projects set the book colors and sizes.
- The original studio illustration lives in art/studio.png. Python builds the pixel background, adds the SVG scenery and sprites, and generates the cards. Edit the project descriptions in scripts/profile_cards.py and the matching accessible links in README.md together.

## Publishing

The refresh workflow runs on main at minutes 13 and 43 UTC, on generator changes and by manual dispatch. It needs permission to push generated files to main. Branch protections can block this. The README uses stable relative paths, so a refresh only commits changed images, data and the collapsible README summary. The separate snake workflow publishes to the output branch. Check both workflows after pushing.
