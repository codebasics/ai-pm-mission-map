# AI Product Manager Mission Map (Codebasics)

Your week-by-week mission map to become a job-ready AI product manager, with free resources.

**Learn → Do → Show → Approach.** Learn just enough about LLMs, RAG, agents and evals. Take one AI product from discovery to launch in 4 missions. Show it as a public case study. Then approach jobs with proof.

## Start here

1. Download [`download/AI Product Manager Mission Map.html`](download/). Open it in any browser. It works offline.
2. Tap **Customize** to fit the map to you: your role today (product manager, project or program manager, BA, engineer, fresher, career break), what you already know, hours per week, and the industry for your case pack.
3. Tap **Sync with GitHub** any time you are online. It pulls this month's map and this week's job pulse from this repo. Offline, you keep the version built into the file.
4. Tick tasks as you go. Connect an Excel tracker (Chrome or Edge) and every tick saves into it. The page creates the tracker for you.

No job guarantee. This map builds real skills and proof of work.

## What is in this repo

| Folder | What it holds |
|---|---|
| `download/` | The offline page |
| `missions/` | The 4 mission kits, 6 industry case packs (company brief, interview notes, tickets, policy) and the templates (AI PRD, golden dataset, eval log, cost model, pitch outline) |
| `content/mission-map.yaml` | Everything in the map, in one file the team edits: learning blocks, video chapters, missions, cohort box |
| `content/mission-map.json` | Built automatically from the YAML. The page reads this |
| `data/job-pulse.json` | Skills the latest AI product manager jobs require, refreshed every Monday |
| `data/ai-pm-jobs.csv` | The job list behind the pulse: title, company, location, source, date, link, skills |
| `skills/` | Free Claude skills: an AI tutor for this map, and interview practice on your own product |
| `scripts/` | The weekly job scan, the content check, and the generators for case packs and mission READMEs |

## The 4 missions: one AI product, start to finish

| # | Mission | Kit |
|---|---|---|
| 1 | Find the AI-shaped problem | [missions/aipm-mission-1-discovery](missions/aipm-mission-1-discovery) |
| 2 | Write the AI PRD and eval plan | [missions/aipm-mission-2-ai-prd](missions/aipm-mission-2-ai-prd) |
| 3 | Vibe-code the prototype and run the evals | [missions/aipm-mission-3-prototype](missions/aipm-mission-3-prototype) |
| 4 | Price it, launch it, pitch it | [missions/aipm-mission-4-launch](missions/aipm-mission-4-launch) |

Pick one industry case pack (retail, banking, healthcare and insurance, food delivery, HR or manufacturing) and keep it for all 4 missions. All companies are fictional AtliQ companies.

## For the Codebasics team

### Content updates
Edit `content/mission-map.yaml` on GitHub and commit. A GitHub job checks it and publishes `content/mission-map.json` within a minute, then rebuilds the page. If you change a mission, run `python scripts/make_mission_readmes.py` so the kit READMEs match. Readable review copy: [`content/CONTENT-PACK.md`](content/CONTENT-PACK.md).

### Weekly job pulse
`.github/workflows/jobs-pulse.yml` runs every Monday. It runs Apify scrapers for LinkedIn (8 countries), Naukri and Indeed, keeps product manager roles that are AI roles (AI in the title, or the job requires LLMs, generative AI, RAG or agents), counts how many require each skill, and commits `data/job-pulse.json` and `data/ai-pm-jobs.csv`.

- One-time setup: add a repo secret `APIFY_TOKEN` (Settings → Secrets and variables → Actions).
- Cost: under $1 a week on Apify. Each run is capped at $1.
- Job descriptions are only read to count skills. They are never stored here.

### Public access
The page reads this repo through `raw.githubusercontent.com`, which only works for a **public** repo. It lives in the public Codebasics org. Keep it public.

### Page code
`page/` (build with `cd page && npm install && cd .. && python page/build.py`; the Build Action does this for you). The page engine is shared with the AI Engineer Mission Map.
