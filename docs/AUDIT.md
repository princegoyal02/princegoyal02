# Profile audit — github.com/Prince770445

Audited 2026-12-26 from the public REST API, the public contribution calendar and the
files inside each repository (READMEs, source, notebooks, model cards, package manifests).
Nothing below is inferred from memory; every claim points at a file.

## 1. Snapshot (before)

| Field | Value |
|---|---|
| Display name | *(empty)* |
| Bio | *(empty)* |
| Location / company / website | *(empty)* |
| Profile README (`Prince770445/Prince770445`) | *does not exist* |
| Public repositories | 19 (14 original with content, 1 fork, 4 empty) |
| Followers / following | 0 / 0 |
| Account created | 2025-01-18 |
| Contributions, last 365 days | 98 on 28 active days (longest streak 4, busiest month April 2026) |
| Pinned repositories | none visible |
| Repository descriptions | 13 of 19 empty; `projectmain` = "a", `abc`/`prince` = "abc" |
| Topics | none on any repository |

### Weaknesses found

1. **No profile README, no bio, no name** — a visitor sees nineteen repository names and nothing else.
2. **Four empty placeholder repositories**: `abc`, `prince`, `Seating-paln` (typo duplicate of `seating-plan`), `FSD--2-` (duplicate of `FSD-2-`). They dilute the list and the duplicate typo looks careless.
3. **Repository naming**: `Adavanced-Packet-Analyzer` (typo: "Adavanced"), `-PavBhaji-Challenge` (leading hyphen), `Saas---Model` (triple hyphen), `FSD-2-`, `projectmain`, `book23BDA70038`, `experiment-1` carry no meaning to a recruiter.
4. **Descriptions**: the four strongest projects (packet analyzer, Knowledge Max, portfolio, Pav Bhaji classifier) have *no* description at all, while the course-work repos do.
5. **Missing documentation**: `SCT_DS_1…4` READMEs are one line ("task N of my data science internship"); `FSD-2-/README.md` is empty; `book23BDA70038/README.md` is 16 bytes.
6. **Vendored junk committed**: `FSD-2-` contains two full virtual environments (`vir-customer/Lib/site-packages`, `vir-order/…`, ~19 MB of Python that is not yours) plus `Testing1.zip`, `Backend/ep13.zip`; `-PavBhaji-Challenge` contains the 87 MB `dataset.zip` **twice** (root and `machinelearningchallenge-master/`) and `__pycache__` folders; `Saas---Model` commits `__pycache__`, a 200 KB `agent_workflow.log` and duplicate output JSON files.
7. **Duplicate trees**: `-PavBhaji-Challenge` holds the same project three times over (`/`, `/machinelearningchallenge-master/`, `/machinelearningchallenge-master/drivebuddy_pavbhaji_classifier/`).
8. **Privacy**: `Portfolio-prince/src/core/content.ts` publishes your personal phone number and e-mail in a public repository (and the deployed site). Your choice, but worth knowing.
9. **Contribution signal is sparse**: 98 contributions in a year with a few bursts; most work lands as single large commits ("first commit", "Initial submission"), so the graph under-represents the actual effort visible in the code.
10. **No topics, no releases, no licence** on most repositories (the packet analyzer and `projectmain` do have MIT licences).
11. **Dead demo link**: `Portfolio-prince`'s homepage `https://portfolio-prince-alpha.vercel.app` returns Vercel `DEPLOYMENT_NOT_FOUND` (404). The README of the repo and your CV point to it. Ready-to-apply fixes are prepared outside this package: `D:\Github\patches\Portfolio-prince\` (GitHub Pages workflow + `vite.config.ts` base path) and `D:\Github\patches\book23BDA70038\` (Render blueprint, `PORT` from the environment, index/health routes, README) — see the `APPLY.md` in each. `book23BDA70038`'s homepage (`https://book23-bda-70038.vercel.app`) is also a 404.

### Strengths found

* **Adavanced-Packet-Analyzer** — the standout: C++20, ~1.9 MB of C++ across `include/`, `src/`, `gui/`, `tests/`, `benchmarks/`; 24 documentation files; measured benchmarks (1.68 M packets/s with 4 workers on a 1 M-packet file, Amdahl analysis of the scaling ceiling); fuzzing and 22 documented malformed-packet cases; an honest *Known limitations* section (live capture untested on a real interface, QUIC header-only, only the MSYS2 build verified). README is evidence-based and reproducible.
* **Knowledge-Max** — a real monorepo (FastAPI API composed of three engine packages, Next.js 16 web app, PostgreSQL + pgvector, Piston sandbox, CI workflow, CHANGELOG with 20 commits over Dec 18–25 2026). Honest status: no real AI provider called yet — the README says so.
* **Portfolio-prince** — original idea (true 4D rotation as the input model), custom GLSL, concept exploration document; was deployed on Vercel (deployment currently missing, see weakness 11). It also contains your CV data, which is what the identity record is grounded in.
* **-PavBhaji-Challenge** — a clean ML pipeline with a committed `model_card.json` (5 models, 5-fold CV, best F1 0.676 / ROC-AUC 0.738) and a data-analysis report.
* **seating-plan** — a 16 KB low-level design document plus a working React prototype that implements every rule in it.
* **SCT_DS_3** — tuned decision tree with recorded results (0.844 test accuracy; gini, depth 4, min leaf 10).

### Languages and technologies verified in code

Python, C++20, TypeScript, JavaScript, HTML/CSS, SQL (SQLAlchemy/Alembic/PostgreSQL), Jupyter;
React, Next.js, Vite, Tailwind CSS, three.js/React Three Fiber, ECharts, Qt 6; FastAPI, Flask,
Node.js/Express, Pydantic; PostgreSQL + pgvector, MongoDB; scikit-learn, pandas, NumPy,
Matplotlib, Seaborn, TF-IDF; Docker, CMake, pytest, Vitest, Playwright, GitHub Actions;
Vercel, Render. **CV-only** (in `content.ts`, no public code): C, Go, Power BI, Hadoop, Spark,
Hive, HBase, Pig, Azure (Data Fundamentals certification, 955/1000).

## 2. After

| Area | Before | After (this package) |
|---|---|---|
| First impression | bare repository list | animated header with your name, a living observatory scene that follows the real sky, a ten-second identity record |
| Identity | no name, no bio | name, study programme, interests, current work, philosophy and goals — all traceable to your repos/CV |
| Projects | unnamed, undescribed | six "experiments" with cards, verified figures, honest status and human-written stories; four more in a collapsible table |
| Skills | none stated | periodic table of 46 technologies with an evidence marker on every tile; no fake percentages |
| Activity | default green squares | contribution galaxy (one star per day, real counts), repository constellation, language spectrum, telemetry, waveform |
| Personality | — | NOVA, the companion robot, with its own sheet and behaviours; a PG monogram; seeded particle art (770445) |
| Links | profile sidebar only | custom connection buttons for GitHub, LinkedIn, Instagram |
| Maintenance | — | GitHub Actions re-renders the sky and the data assets every four hours onto a `live` branch; `main` stays clean; failures fall back to cached data |

## 3. Suggested bio (160-character limit)

> CS student building measured things: a C++20 deep-packet-inspection engine, an AI interview simulator, and a 4D portfolio. Curious about data, systems and the sky.

Shorter alternative:

> Computer-science student · C++ packet analysis · ML & data science · interview-simulator platform · exploring the universe through code, data and curiosity.

Profile fields to fill: **Name** "Prince Goyal", **Location** "Punjab, India" (or as you prefer), **Website** `https://portfolio-prince-alpha.vercel.app`.

## 4. Recommended pinned repositories (six)

1. `Adavanced-Packet-Analyzer` — the flagship.
2. `Knowledge-Max` — largest, most current platform work.
3. `Portfolio-prince` — originality + live demo.
4. `-PavBhaji-Challenge` — end-to-end ML with a model card.
5. `seating-plan` — design document + implementation.
6. `projectmain` — HubShop (listed in your CV, full-stack, MIT licence). Alternative: `SCT_DS_3` if you prefer to show the data-science internship.

## 5. Suggested repository names and descriptions (proposals only — nothing has been renamed)

| Current name | Suggested name | Suggested description (≤ 120 chars) | Topics |
|---|---|---|---|
| `Adavanced-Packet-Analyzer` | `advanced-packet-analyzer` | C++20 network packet analyzer with deep packet inspection: PCAP/PCAPNG, flows, TLS-SNI app classification, Qt 6 GUI | `cpp20` `dpi` `pcap` `networking` `qt6` |
| `Knowledge-Max` | `knowledge-max` | AI interview simulator and knowledge-development platform with an evidence-based Knowledge DNA model (Next.js + FastAPI) | `fastapi` `nextjs` `postgresql` `pgvector` `education` |
| `Portfolio-prince` | `hyperlattice` | Four-dimensional portfolio: rotate a tesseract through 4-space to read the CV. React, three.js, custom GLSL | `threejs` `react-three-fiber` `portfolio` `webgl` |
| `-PavBhaji-Challenge` | `pavbhaji-text-classifier` | Text-only classifier for #pavbhaji Instagram posts: TF-IDF + lexicons, 5 models under 5-fold CV, model card included | `scikit-learn` `nlp` `tf-idf` `classification` |
| `seating-plan` | `seat-booking-system` | Organization seat booking: LLD document + React prototype enforcing squad rotation, floater seats, holidays, 3 PM window | `react` `vite` `system-design` |
| `projectmain` | `hubshop-pwa` | HubShop — offline-first PWA e-commerce front end with a Node/Express + MongoDB back end | `pwa` `react` `express` `mongodb` |
| `Saas---Model` | `saas-research-agent` | Two-pass agentic research & verification pipeline over 100 SaaS apps with an interactive HTML case-study dashboard | `python` `llm` `agents` |
| `FSD-2-` | `fullstack-labs` | Full-stack course labs: Flask REST APIs, microservices, pytest/Vitest testing, GitHub Actions CI | `flask` `pytest` `vitest` |
| `SCT_DS_1…4` | keep (internship naming convention) | e.g. `SCT_DS_3`: "Decision-tree classifier for heart-disease prediction — SkillCraft DS internship task 3 (0.844 test accuracy)" | `data-science` `pandas` `scikit-learn` |
| `experiment-1` | `react-university-portal` | React + Vite routing exercise: university portal with course pages | `react` |
| `book23BDA70038` | `express-book-api` | Express in-memory REST API for books (course exercise) | `express` |

Renaming on GitHub keeps redirects for the old URL, so links in your CV keep working; still, do it yourself and only if you want to.

### Clean-up suggestions (your call, not done automatically)

* Delete or archive `abc`, `prince`, `Seating-paln`, `FSD--2-` (empty).
* In `FSD-2-`: remove the committed virtual environments and zip files, add a `.gitignore`.
* In `-PavBhaji-Challenge`: keep one copy of the project, drop `dataset.zip` from git (use a release asset or a download script), remove `__pycache__`.
* In `Saas---Model`: remove `__pycache__` and the log file.
* Add one-paragraph READMEs to `SCT_DS_1…4` (what the dataset is, what was found).
* Consider removing the phone number from `Portfolio-prince/src/core/content.ts`.

## 6. Open questions for you (the README avoids guessing)

1. **Motivation** — what made you start the packet analyzer and Knowledge Max? The stories say what the repos say; a sentence from you would make them yours.
2. **Learning / goals** — the identity record lists what your repositories' own "next steps" say. Replace with your real plans if different (`scripts/generate_identity.py`).
3. **CV-only technologies** — keep C, Go, Power BI, Hadoop, Spark, Azure on the periodic table (hollow markers) or remove them?
4. **Location** — the scene uses Maur Mandi, Punjab (from your CV) for sunrise/sunset. Fine, or would you rather use a timezone only?
5. **Pin #6** — `projectmain` (HubShop) or `SCT_DS_3`?
