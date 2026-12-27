# Setup — publishing the Midnight Observatory

Nothing in this folder touches your GitHub account until you push it. Read the
checklist, look at `PREVIEW.html`, then publish when you are happy.

## What you need

* A GitHub account (`Prince770445`) — no paid services, no third-party apps.
* Git on your machine.
* Python 3.11+ only if you want to regenerate assets locally (`pip install -r requirements.txt`).
  GitHub Actions regenerates the data-driven assets for you, so this is optional.

## 1. Create the profile repository

1. On GitHub choose **New repository**.
2. Name it exactly **`Prince770445`** (same as your username — this is what makes the README
   appear on your profile page).
3. Public, **without** a README/licence/.gitignore (this folder already has them).

## 2. Push this folder

```bash
cd Prince770445
git init
git add .
git commit -m "The Midnight Observatory"
git branch -M main
git remote add origin https://github.com/Prince770445/Prince770445.git
git push -u origin main
```

## 3. Let Actions write to the `live` branch

1. Repository → **Settings → Actions → General → Workflow permissions** →
   choose **Read and write permissions** → Save.
2. Repository → **Actions** tab → *Update observatory* → **Run workflow** (or just wait:
   the push you made already triggered it).
3. After ~1 minute a `live` branch appears containing the freshly rendered
   `assets/` (sky for the current hour, galaxy, constellation, languages, telemetry).

The README loads the data-driven images from that branch:
`https://raw.githubusercontent.com/Prince770445/Prince770445/live/assets/...`.
Until the first run finishes those six images show as broken; everything else is
served from `main` immediately.

The workflow runs every four hours and force-pushes a single commit to `live`;
`main` is never touched by the bot, so your commit history stays yours.

## 4. Profile polish (manual, 5 minutes)

* **Bio** — paste the line used at the top of the README (also in `docs/AUDIT.md`, "Suggested bio"):
  `CS student building measured things: a C++20 deep-packet-inspection engine, an AI interview simulator, and a 4D portfolio. Curious about data, systems and the sky.`
* **Pinned repositories** — profile → *Customize your pins* → the six listed in `docs/AUDIT.md`.
* **Repository descriptions / topics** — proposed one-liners are in `docs/AUDIT.md`;
  set them in each repository's *About* box. (Renames are suggestions only — nothing is
  renamed automatically.)
* Set your name and location in profile settings; both are currently empty.

## Regenerating locally

```bash
pip install -r requirements.txt
python scripts/generate_all.py              # everything except the GIF, from cached data
python scripts/generate_all.py --fetch      # refresh GitHub data first (set GITHUB_TOKEN for GraphQL)
python scripts/generate_all.py --header     # also rebuild header.gif (about 1 minute)
python scripts/generate_observatory.py --all-phases   # one SVG per lighting phase for previews
python scripts/generate_concepts.py         # the five concept paintings
```

Open `PREVIEW.html` in a browser to see the README with every animation running.

## Changing things

| Want to… | Edit |
|---|---|
| Change the observer site / timezone used for the sky | `scripts/config.py` (`OBSERVER`) |
| Change the tagline or name text | `scripts/common.py` (`TAGLINE`, `FULL_NAME`) |
| Add / remove a technology tile | `scripts/generate_techstack.py` (`CATEGORIES`) |
| Edit a project card | `scripts/generate_projects.py` (`PROJECTS`) |
| Edit the identity record | `scripts/generate_identity.py` (`FIELDS`) |
| Exclude a repo from the constellation or language stats | `scripts/config.py` |
| Change NOVA's look or expressions | `scripts/common.py` (`nova`, `NOVA_CSS`) |
| Change the palette | `scripts/common.py` (colour constants) |

Then run the matching generator (or `generate_all.py`) and commit the result.

## Notes

* The scene's lighting uses the location published in your portfolio CV
  (Maur Mandi, Punjab). Set `latitude`/`longitude` to `None` in `config.py` for a
  plain wall-clock schedule, or change the timezone.
* GitHub disables scheduled workflows in repositories with no activity for 60 days;
  re-enable it from the Actions tab if the sky stops changing.
* Images are cached by GitHub's image proxy for a while after each update — a change
  can take a few minutes to show on the profile page.
