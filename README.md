<!--
  PRINCE GOYAL — THE MIDNIGHT OBSERVATORY
  Everything below is generated locally by scripts/ (Python, standard library + Pillow/numpy
  for the GIF). Data-driven assets are re-rendered by .github/workflows/update-profile.yml
  onto the `live` branch; static artwork lives in assets/ on main. See SETUP.md.
-->

<p align="center">
  <img src="assets/header/header.gif" width="100%" alt="PRINCE GOYAL. Particles on Lissajous orbits converge into the name over a dark coordinate grid while a three-ring orbital structure turns; a scanning wave passes across the letters and the tagline 'Exploring the universe through code, data and curiosity.' is typed underneath.">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/Prince770445/Prince770445/live/assets/scene/observatory.svg" width="100%" alt="The Midnight Observatory: a developer codes at a three-monitor workstation inside a mountain research station while NOVA, a small floating robot, tours the room; a telescope points through the panoramic window at the Moon over layered mountains, a satellite dish turns on the ridge, a ceiling fan spins, coffee steams, and a desk hologram shows the planets of the solar system. Re-rendered every four hours.">
</p>

<p align="center"><sub>
The sky over the station follows the real Sun: morning, afternoon, evening and night are chosen from the solar altitude at the station's site, the Moon shows its computed phase, and the hologram shows the eight planets at their heliocentric positions right now. Re-rendered every four hours by GitHub Actions. Everything else — the mountains, the robot, the plant — is artwork.
</sub></p>

<br>

<p align="center"><b>CS student building measured things: a C++20 deep-packet-inspection engine, an AI interview simulator, and a 4D portfolio. Curious about data, systems and the sky.</b></p>

I'm Prince, a computer-science student who likes systems that can be measured. The three things on my desk right now are the packet analyzer, which identifies applications inside encrypted traffic without decrypting anything; the interview platform, which keeps an evidence ledger of what you actually know; and a portfolio you read by rotating a tesseract. Before them there were decision trees, Titanic survivors and a lot of pav bhaji. The common thread is curiosity about how things work — and a README that says what was tested and what was not.

<p align="center">
  <img src="assets/panels/identity.svg" width="100%" alt="Identity record: Prince Goyal, B.E. Computer Science at Chandigarh University (2023–present). Interests: systems programming, data science, intelligent systems, network security, interactive 3D. Currently learning production FastAPI and Next.js platforms, LLM provider integration and multithreaded C++20 pipelines. Current experiments: Knowledge Max, Advanced Packet Analyzer v2, Hyperlattice. Philosophy: measure before claiming. Technologies: Python, C++, TypeScript, React/Next.js, FastAPI, PostgreSQL, scikit-learn, pandas, Docker, CMake. Goals: run Knowledge Max on a real model provider, validate live capture in the analyzer, publish more research (ICCNCT 2026). A Lorenz attractor is drawn beside the record.">
</p>

<p align="center"><img src="assets/animations/divider.svg" width="100%" alt=""></p>

## Meet NOVA

<p align="center">
  <img src="assets/nova/nova_card.svg" width="100%" alt="NOVA, unit 01: a small spherical robot with two cyan eyes, an antenna beacon and a violet magnetic levitation ring, hovering in a star-filled live feed beside its specification sheet. It blinks, looks at the visitor every eleven seconds and reacts to a meteor every fourteen seconds.">
</p>

NOVA is the station's companion unit — a curious, mildly nosy sphere that watches the code compile, scans the sky, chases stray particles and fixes the small things (never the coffee). You'll find it touring the observatory above, piloting the ship through the contribution galaxy below, and signing off at the end. Character sheet: [`assets/nova/nova_sheet.svg`](assets/nova/nova_sheet.svg).

<p align="center"><img src="assets/animations/divider.svg" width="100%" alt=""></p>

## Experiment Archive

<p align="center">
  <a href="https://github.com/Prince770445/Adavanced-Packet-Analyzer"><img src="assets/projects/exp-01-packet-analyzer.svg" width="49%" alt="EXP-01 Advanced Packet Analyzer: deep packet inspection engine in C++20. Problem: encrypted traffic hides which application a connection belongs to. Solution: decode every layer, group packets into flows and classify applications from TLS SNI, HTTP Host, DNS and ALPN evidence without decryption. 1.68 million packets per second with four workers, 40 application signatures, 22 malformed-packet cases. Status: active."></a>
  <a href="https://github.com/Prince770445/Knowledge-Max"><img src="assets/projects/exp-02-knowledge-max.svg" width="49%" alt="EXP-02 Knowledge Max: AI interview simulator with a Knowledge DNA model. Problem: interview-prep tools give feedback but never track what you actually know. Solution: a closed loop of assess, find gaps, teach, practice, interview and re-assess on an evidence ledger per topic. 21 interview subjects, 144 coding problems, 8 sandbox languages. Status: version 0.9, in development."></a>
</p>
<p align="center">
  <a href="https://github.com/Prince770445/Portfolio-prince"><img src="assets/projects/exp-03-hyperlattice.svg" width="49%" alt="EXP-03 Hyperlattice Portfolio: a four-dimensional portfolio you rotate by hand. The CV lives in the eight cells of a tesseract; dragging rotates it through the fourth dimension until a chamber enters 3-space. React, TypeScript, three.js, custom GLSL. Status: source available; deployment currently offline."></a>
  <a href="https://github.com/Prince770445/-PavBhaji-Challenge"><img src="assets/projects/exp-04-pavbhaji.svg" width="49%" alt="EXP-04 Pav Bhaji Text Classifier: is this Instagram post really about pav bhaji? Text-only pipeline with word and character TF-IDF, engagement features and food lexicons, five models under five-fold cross-validation. F1 0.676 and ROC-AUC 0.738 for the best model, 452 labelled posts. Status: complete."></a>
</p>
<p align="center">
  <a href="https://github.com/Prince770445/seating-plan"><img src="assets/projects/exp-05-seat-booking.svg" width="49%" alt="EXP-05 Organization Seat Booking: rule-driven office seat reservations. A React seat map that enforces batch eligibility, floater versus regular seats, holidays and the 3 PM booking window across 50 seats and 10 squads. Status: prototype."></a>
  <a href="https://github.com/Prince770445/SCT_DS_3"><img src="assets/projects/exp-06-skillcraft-ds.svg" width="49%" alt="EXP-06 Data Science Internship Series at SkillCraft Technology: four analysis tasks on habits, Titanic survival, heart disease and road accidents, with a tuned decision tree reaching 0.844 test accuracy. Status: complete, 2025."></a>
</p>

**EXP-01 · [Advanced Packet Analyzer](https://github.com/Prince770445/Adavanced-Packet-Analyzer)** — Almost all traffic is encrypted, but protocols still leak a little by design: the TLS Client Hello carries the server name, HTTP has a Host header, DNS answers map names to addresses. The analyzer reads a PCAP (or a live interface), decodes every layer, groups packets into bidirectional flows and uses that metadata to say *this connection is Netflix, confirmed* or *inferred* or honestly *unknown* — nothing is decrypted. The first version was a student prototype (kept as `v1.0-original`); version 2.0 is a ground-up rebuild with a reader → worker pool → ordered sink pipeline that produces byte-identical results for any thread count, a Qt 6 desktop app, fuzzed parsers and a benchmark suite. The numbers on the card are the ones measured in the repository. What's still open: live capture is implemented against Npcap but has not been tested on a real interface, QUIC gives header metadata only, and only the MSYS2/GCC build has been exercised.

**EXP-02 · [Knowledge Max](https://github.com/Prince770445/Knowledge-Max)** — Most interview tools ask a question, grade the answer and forget you. Knowledge Max keeps a per-topic model — *Knowledge DNA* — built only from evidence: every interview, quiz and flashcard feeds mastery, confidence and trend values for 350+ topics, and a gap radar turns recurring weaknesses into a learning plan. It's a monorepo with a Next.js 16 front end and a FastAPI back end composed of three engine packages (AI, assessment, knowledge), PostgreSQL + pgvector, a Piston sandbox for 144 original coding problems in eight languages, and voice interviews on the browser's speech API. Honest status, in the repo's own words: everything runs on a clearly labelled simulated AI provider until a real key is configured, so evaluation quality on a real model is not yet measured.

**EXP-03 · [Hyperlattice](https://github.com/Prince770445/Portfolio-prince)** — Portfolios get scrolled and forgotten, so this one has no scrolling at all. A tesseract floats in a void; dragging doesn't orbit a camera, it rotates the object through the XW and YW planes of four-dimensional space, and each of its eight cubic cells is a chamber of the CV. The name is carved as 4D glyphs that only read clearly when the artifact is aligned with our 3-space; GitHub, LinkedIn, Instagram and LeetCode are the other regular polytopes orbiting it. All geometry is procedural, all shaders are custom GLSL, nothing is downloaded. Five concepts were explored before this one won (`CONCEPTS.md` in the repo). Type `prince` on the page to unfold it. (The Vercel deployment is currently offline — run it locally with `npm run dev` until it's redeployed.)

**EXP-04 · [Pav Bhaji Text Classifier](https://github.com/Prince770445/-PavBhaji-Challenge)** — A data pre-processing challenge from DriveBuddyAI with one hard rule: decide whether an Instagram post shows pav bhaji using *only* the post's text metadata — no images, no CNNs. The catch is hashtag spam: food bloggers tag `#pavbhaji` on momos. The pipeline builds word and character TF-IDF features, engagement statistics and food lexicons, then runs five models under 5-fold cross-validation. Multinomial Naive Bayes won on F1 (0.676, ROC-AUC 0.738, from the committed model card). Modest numbers, honestly reported — captions are a weak signal, and the model card says so.

**EXP-05 · [Organization Seat Booking](https://github.com/Prince770445/seating-plan)** — Ten squads, fifty seats, two batches that swap days every ISO week, floater seats for people without a designation, holidays, and a rule that advance booking opens at 15:00. The repository is a low-level design document plus a React prototype that enforces all of it on a visual seat map, with a small dev tool to simulate the clock so the time rules can be tested without touching the OS. It runs on mock data; a back end is the natural next step.

**EXP-06 · [SkillCraft Data Science tasks](https://github.com/Prince770445/SCT_DS_3)** — Four notebooks from a summer-2025 data science internship: a distribution study of student habits ([SCT_DS_1](https://github.com/Prince770445/SCT_DS_1)), Titanic survival by sex and age band ([SCT_DS_2](https://github.com/Prince770445/SCT_DS_2)), a decision-tree classifier for heart disease tuned over depth, criterion and leaf size to 0.844 test accuracy ([SCT_DS_3](https://github.com/Prince770445/SCT_DS_3)), and road-accident patterns by weekday, weather and road class ([SCT_DS_4](https://github.com/Prince770445/SCT_DS_4)). Small, but they're where the pandas habits started.

<details>
<summary><b>Other experiments on file</b></summary>
<br>

| Repository | What it is | Status |
|---|---|---|
| [projectmain](https://github.com/Prince770445/projectmain) | HubShop — offline-first PWA e-commerce front end with a Node/Express + MongoDB back end | prototype |
| [Saas---Model](https://github.com/Prince770445/Saas---Model) | Two-pass agentic research & verification pipeline over 100 SaaS apps with an HTML case-study dashboard | challenge submission |
| [FSD-2-](https://github.com/Prince770445/FSD-2-) | Full-stack course labs: Flask REST APIs, microservices, pytest/Vitest testing with GitHub Actions CI | coursework |
| [experiment-1](https://github.com/Prince770445/experiment-1) · [book23BDA70038](https://github.com/Prince770445/book23BDA70038) | React routing exercise · Express in-memory book API | coursework |

</details>

<p align="center"><img src="assets/animations/divider.svg" width="100%" alt=""></p>

## Instruments

<p align="center">
  <img src="assets/stack/periodic_table.svg" width="100%" alt="Periodic table of technologies in eight groups: languages (Python, C++, TypeScript, JavaScript, SQL, C, Go, HTML/CSS), databases (PostgreSQL, pgvector, MongoDB), data science (pandas, NumPy, Matplotlib, Seaborn, Jupyter, Power BI, Apache Spark, Hadoop), cloud and infrastructure (Vercel, Render, Docker, Azure), frontend (React, Next.js, Vite, Tailwind CSS, three.js, ECharts, Qt 6), AI and ML (scikit-learn, TF-IDF/NLP, LLM adapters, model evaluation), backend (FastAPI, Flask, Node.js, Express, SQLAlchemy, Pydantic) and developer tools (Git, GitHub Actions, CMake, pytest, Vitest, Playwright). Filled markers have evidence in public repositories; hollow markers are listed in the CV only.">
</p>

<p align="center"><sub>Filled marker = found in a public repository · hollow marker = listed in my CV, not yet in public code. No proficiency bars on purpose.</sub></p>

<p align="center"><img src="assets/animations/divider.svg" width="100%" alt=""></p>

## Contribution Galaxy

<p align="center">
  <img src="https://raw.githubusercontent.com/Prince770445/Prince770445/live/assets/statistics/galaxy.svg" width="100%" alt="Contribution galaxy: every star is one day of the last year of GitHub activity; star size and brightness follow the real contribution count. Months are angular sectors, weekdays are rings from Sunday inside to Saturday outside. A small spacecraft piloted by NOVA leaves the observatory, orbits through the sectors pulsing each active day's star as it passes, and returns.">
</p>

<p align="center"><sub>
How to read it: each star is one day of the past 365; size and brightness are the real contribution count for that day, so empty days stay faint. The twelve sectors are months, the seven rings are weekdays. NOVA's ship, its trail and the nebula are decorative; the pulses are timed to the stars the ship actually passes. Regenerated by GitHub Actions from the public contribution calendar.
</sub></p>

<p align="center">
  <img src="https://raw.githubusercontent.com/Prince770445/Prince770445/live/assets/statistics/constellation.svg" width="100%" alt="Repository constellation: original public repositories drawn as stars whose size follows repository size, linked whenever two repositories share a programming language; thicker links mean more shared languages.">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/Prince770445/Prince770445/live/assets/statistics/languages.svg" width="49%" alt="Language spectrum: radial chart of bytes of code per language across original public repositories, with vendored virtual environments excluded.">
  <img src="assets/nova/nova_sheet.svg" width="49%" alt="NOVA character design sheet: anatomy callouts, six expressions and six activity poses.">
</p>

<details>
<summary><b>Telemetry</b> · measured GitHub activity</summary>
<br>
<p align="center">
  <img src="https://raw.githubusercontent.com/Prince770445/Prince770445/live/assets/statistics/panel.svg" width="100%" alt="Telemetry panel: contributions in the last year, active days, longest streak, busiest month, busiest day, original repositories, languages in use and the account creation date, measured from the GitHub API.">
  <img src="https://raw.githubusercontent.com/Prince770445/Prince770445/live/assets/statistics/waveform.svg" width="100%" alt="Contribution waveform: weekly contribution totals over the last year drawn as the envelope of a travelling wave.">
</p>
</details>

<p align="center"><img src="assets/animations/divider.svg" width="100%" alt=""></p>

## Establish Connection

<p align="center">
  <a href="https://github.com/Prince770445"><img src="assets/icons/github.svg" width="32%" alt="GitHub — @Prince770445"></a>
  <a href="https://www.linkedin.com/in/prince-goyal-2b8a80284/"><img src="assets/icons/linkedin.svg" width="32%" alt="LinkedIn — Prince Goyal"></a>
  <a href="https://www.instagram.com/princegoyal8555/"><img src="assets/icons/instagram.svg" width="32%" alt="Instagram — @princegoyal8555"></a>
</p>

<p align="center">
  <img src="assets/footer/closing.svg" width="100%" alt="Closing transmission: a gravitational-wave chirp — inspiral, merger and ringdown — travels across the panel while two masses orbit on the right and NOVA waves goodbye.">
</p>

<p align="center"><sub>
The waveform follows the leading-order inspiral model — frequency rising as (t꜀ − t)<sup>−3/8</sup>, amplitude as f<sup>2/3</sup>, then a damped ringdown. Two black holes needed a billion years to send that signal; this page needed a Python script. Both are worth listening to.
</sub></p>

<p align="center">
  <img src="assets/icons/pg_monogram.svg" width="72" alt="PG monogram">
  <br>
  <sub>Thanks for visiting the station. The telescope is always pointed somewhere new — come back and see what it found.</sub>
</p>
