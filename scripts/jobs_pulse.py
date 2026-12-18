"""Weekly AI product manager job pulse for the Mission Map.

Scrapes the latest AI product manager job posts from LinkedIn (8 countries), Naukri, Indeed and Glassdoor with Apify,
and finds which skills the jobs ACTUALLY REQUIRE: a skill counts only when it appears outside the nice-to-have parts
of the job description (preferred, good to have, bonus, "is a plus"). Then writes two small files the Mission Map page reads:

  data/job-pulse.json   required-skill shares (all, by region, by experience), counts, dates
  data/ai-pm-jobs.csv   one row per job: title, company, location, country, source, date, years, link, skills

Search terms: AI Product Manager, Generative AI Product Manager, Product Manager AI.
Cleaning: 1) one row per job link, 2) one row per job title and company, 3) only product manager, product owner and
head of product titles, and only AI roles: AI in the title (AI, Gen AI, LLM, ML, agentic, conversational) or a job that
requires LLMs, generative AI or agents. Project, program, marketing and sales roles are left out.
Final list: up to the latest 1,000 posts, split across countries by a fixed share.

Extra jobs can be added from data/seed/*.json (rows in the same shape as to_row returns).
Full job descriptions are only read to find skills. They are never stored in this repo.

Needs the APIFY_TOKEN environment variable (a GitHub Actions secret). Cost is under $1 per run.
Usage:
  python scripts/jobs_pulse.py                 # scrape fresh and write data/
  python scripts/jobs_pulse.py --no-scrape     # rebuild from data/seed only (for testing)
"""
import json, re, csv, os, sys, glob, math, datetime, html, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

TOKEN = os.environ.get("APIFY_TOKEN", "")
API = "https://api.apify.com/v2"
KEYWORDS = [k.strip() for k in os.environ.get("JOB_KEYWORDS", "AI Product Manager,Generative AI Product Manager,Product Manager AI").split(",") if k.strip()]
LI = lambda loc: (lambda kw, n: {"keywords": kw, "location": loc, "datePosted": "r2592000", "limit": n})
SOURCES = [
    ("LinkedIn", "India", "valig~linkedin-jobs-scraper", LI("India"), 300),
    ("LinkedIn", "United States", "valig~linkedin-jobs-scraper", LI("United States"), 450),
    ("LinkedIn", "United Kingdom", "valig~linkedin-jobs-scraper", LI("United Kingdom"), 240),
    ("LinkedIn", "Germany", "valig~linkedin-jobs-scraper", LI("Germany"), 150),
    ("LinkedIn", "Canada", "valig~linkedin-jobs-scraper", LI("Canada"), 150),
    ("LinkedIn", "Singapore", "valig~linkedin-jobs-scraper", LI("Singapore"), 90),
    ("LinkedIn", "UAE", "valig~linkedin-jobs-scraper", LI("United Arab Emirates"), 90),
    ("LinkedIn", "Australia", "valig~linkedin-jobs-scraper", LI("Australia"), 90),
    ("Naukri", "India", "valig~naukri-jobs-scraper", lambda kw, n: {"keywords": kw, "jobAge": "30", "sort": "f", "limit": n}, 250),
    ("Indeed", "United States", "valig~indeed-jobs-scraper", lambda kw, n: {"title": kw, "country": "us", "datePosted": "14", "limit": n}, 200),
]
QUOTA = {"India": 300, "United States": 300, "United Kingdom": 130, "Germany": 70, "Canada": 70, "Singapore": 45, "UAE": 45, "Australia": 40}
KEEP = sum(QUOTA.values())   # 1,000
MAX_AGE_DAYS = 45
MIN_JOBS = 150
MIN_TEXT = 200               # posts with a shorter description are listed but not used for skill shares

TECH = {  # label: regex on lower-cased title + description. Labels match skill_map in content/mission-map.yaml
    "LLMs and generative AI": r"\b(llms?|large language models?|generative ai|gen ?ai|genai|gpt-?\d*|chatgpt|openai|anthropic|claude|gemini|foundation models?)\b",
    "RAG and knowledge bases": r"\b(rag|retrieval[- ]augmented|vector (?:db|database|databases|store|search)|embeddings?|knowledge bases?|semantic search)\b",
    "AI agents and agentic workflows": r"\b(ai agents?|agentic|copilots?|multi[- ]agent|autonomous agents?|tool calling|mcp|model context protocol)\b",
    "Prompt and context engineering": r"\b(prompt engineering|prompt design|prompting|prompts|context engineering|system prompts?)\b",
    "AI evaluation and quality": r"\b(evals?|evaluations?|model performance|model quality|hallucinations?|benchmark\w*|llm[- ]as[- ]a[- ]judge|quality metrics)\b",
    "Responsible AI and governance": r"\b(responsible ai|ai ethics|ethical ai|bias|fairness|ai governance|governance|eu ai act|ai safety|trust and safety)\b",
    "Data and analytics (SQL, dashboards)": r"\b(sql|tableau|power bi|looker|amplitude|mixpanel|product analytics|dashboards?|data analysis)\b",
    "Experimentation and A/B testing": r"\b(a/b test\w*|ab test\w*|experimentation|experiments?|hypothesis)\b",
    "ML fundamentals": r"\b(machine learning|ml models?|deep learning|nlp|natural language processing|computer vision|predictive models?|recommendation (?:systems?|engines?)|data science)\b",
    "Prototyping and vibe coding": r"\b(prototyp\w*|vibe[- ]?cod\w*|lovable|cursor|replit|figma make|no[- ]code|low[- ]code|mvps?)\b",
    "Automation tools (n8n, Zapier)": r"\b(n8n|zapier|make\.com|workflow automation|power automate|rpa)\b",
    "AI UX and trust": r"\b(user experience|ux|ui/ux|design thinking|human[- ]in[- ]the[- ]loop|conversational (?:ui|design|ai)|user trust)\b",
    "PRDs and requirements": r"\b(prds?|product requirements?|requirements documents?|user stories|acceptance criteria|product specs?)\b",
    "User research and discovery": r"\b(user research|customer research|product discovery|discovery|customer interviews?|user interviews?|usability|jobs[- ]to[- ]be[- ]done|jtbd|personas?)\b",
    "Roadmapping and prioritisation": r"\b(roadmaps?|roadmapping|prioriti[sz]\w*|backlogs?|okrs?)\b",
    "Pricing and unit economics": r"\b(pricing|monetization|monetisation|unit economics|p&l|business cases?|roi)\b",
    "Go-to-market and strategy": r"\b(go[- ]to[- ]market|gtm|product strategy|market research|competitive (?:analysis|landscape)|positioning|product launch\w*)\b",
    "Working with engineering teams": r"\b(engineering teams?|ml engineers|ai engineers|data scientists|technical teams?|agile|scrum|jira)\b",
    "Observability and monitoring": r"\b(observability|monitoring|telemetry|tracing|drift)\b",
    "Data strategy and readiness": r"\b(data strategy|data quality|data governance|data pipelines?|training data|data labell?ing)\b",
    "APIs and technical fluency": r"\b(apis?|technical background|computer science|cloud|aws|azure|gcp|python|system design|architecture)\b",
}
CORE = {  # core (soft) skills
    "Communication": r"\b(communication skills?|communicat\w+ (?:clearly|effectively)|written and verbal|verbal and written|excellent communication|storytelling)\b",
    "Stakeholder management": r"\b(stakeholders?|business partners?|client[- ]facing|customer[- ]facing|executives?|leadership team)\b",
    "Problem solving": r"\b(problem[- ]solving|analytical (?:skills|thinking|mindset)|critical thinking|structured thinking)\b",
    "Collaboration": r"\b(cross[- ]functional|collaborat\w+|team ?player|teamwork)\b",
    "Ownership": r"\b(ownership|end[- ]to[- ]end|self[- ]starter|self[- ]motivated|proactive|fast[- ]paced|ambiguity)\b",
    "Product thinking": r"\b(product (?:sense|thinking|mindset|intuition)|customer[- ]centric|user[- ]centric|user needs|customer needs|customer obsess\w*)\b",
    "Documentation and presenting": r"\b(documentation|present(?:ing|ations?) to|demos?|written communication)\b",
    "Mentoring and leadership": r"\b(mentor\w*|lead(?:ing)? (?:a )?team|leadership|coach\w*|influence without authority)\b",
    "Learning agility": r"\b(continuous learning|learn quickly|quick learner|stay (?:up[- ]to[- ]date|current)|keep up with|curiosity|curious)\b",
    "Data-driven decisions": r"\b(data[- ]driven|metrics[- ]driven|kpis?|success metrics|north star)\b",
}
SKILLS = {**TECH, **CORE}
RX = {k: re.compile(v, re.I) for k, v in SKILLS.items()}

# Title filter: product manager family only, AI roles only.
TITLE_ROLE = re.compile(r"\b(product managers?|product owners?|product leads?|head of product|director of product|product director|vp,? product|group product manager|product management)\b", re.I)
TITLE_AI = re.compile(r"\b(ai|a\.i\.|gen ?ai|genai|generative|llms?|agentic|agents?|artificial intelligence|machine learning|ml|conversational|copilot|data ?& ?ai|ai/ml)\b", re.I)
TITLE_OUT = re.compile(r"project manager|program manager|programme manager|product marketing|marketing manager|sales|account manager|intern\b|internship|trainer|tutor|annotat", re.I)
AI_REQUIRED = {"LLMs and generative AI", "AI agents and agentic workflows", "RAG and knowledge bases"}

def ai_title(t):
    return bool(TITLE_ROLE.search(t) and not TITLE_OUT.search(t))

def ai_role(r):
    """An AI PM role: AI in the title, or a PM job that requires LLMs, generative AI, RAG or agents."""
    return bool(TITLE_AI.search(r["title"]) or AI_REQUIRED & set(r["required"]))

# Phrases that open a nice-to-have part, and phrases that open a required (or neutral) part again.
OPT_H = r"(?:nice|good|great)[- ]to[- ]have(?:\s+(?:skills?|qualifications?|experience))?|preferred(?:\s+(?:skills?|qualifications?|experience|candidate profile))?|desirable(?:\s+skills?)?|desired skills?|bonus(?: points| skills)?|added advantage|optional skills?|plus(?: points)?"
REQ_H = r"must[- ]to[- ]have(?:\s+skills?)?|must[- ]have(?:\s+skills?)?|mandatory(?:\s+skills?)?|required(?:\s+(?:skills?|qualifications?|experience))?|requirements|key responsibilities|responsibilities|roles? (?:&|and) responsibilities|qualifications?|technical skills|key skills|skills required|experience required|what you.?ll (?:do|own|need)|what we.?re looking for|who you are|your profile|job description|job summary|about the role|role overview|educational qualification|experience"
IGN_H = r"about (?:us|the company|company)|who we are|what we offer|benefits|perks|why join(?: us)?|compensation|equal opportunity|our culture|how to apply|notice period"
HEAD = re.compile(rf"(?i)(?:^|(?<=[\n.:;!?•\-–|]))\s*({OPT_H}|{REQ_H}|{IGN_H})\s*(?::|-|–|\n|(?=\s+[A-Z]))")
OPT_RX, IGN_RX = re.compile(rf"(?i)^(?:{OPT_H})"), re.compile(rf"(?i)^(?:{IGN_H})")
SENT_OPT = re.compile(r"(?i)\b(is|are|would be|will be) (?:a )?(?:plus|bonus|advantage|added advantage|nice to have|good to have|preferred)\b|\b(?:nice|good) to have\b|\bpreferred\b|\bbonus\b|\badded advantage\b|\bdesirable\b")

def split(text):
    """Split a job description into (required, optional) text.
    Text under a nice-to-have heading, and single sentences marked as a plus, are optional.
    Everything else (responsibilities, requirements, unlabelled text) counts as required.
    Company boilerplate (about us, benefits) is dropped."""
    t = str(text or "")
    # A heading in the middle of a line ("... Generative AI Good to have skills: AWS") starts a new part.
    t = re.sub(rf"(?i)\s((?:{OPT_H}|{REQ_H}|{IGN_H}))\s*:", lambda m: "\n" + m.group(1) + ":", t)
    parts, pos, state = [], 0, "req"
    for m in HEAD.finditer(t):
        parts.append((state, t[pos:m.start(1)]))
        h = m.group(1)
        state = "opt" if OPT_RX.match(h) else "ign" if IGN_RX.match(h) else "req"
        pos = m.end()
    parts.append((state, t[pos:]))
    req, opt = [], []
    for st, seg in parts:
        if st == "ign":
            continue
        for s in re.split(r"(?<=[.!?;])\s+|\n+|\s+[•·]\s+", seg):
            if not s.strip():
                continue
            (opt if st == "opt" or SENT_OPT.search(s) else req).append(s)
    return " ".join(req), " ".join(opt)


YEARS = re.compile(r"(?i)(\d{1,2})\s*(?:\+|plus)?\s*(?:-|to|–)?\s*(?:\d{1,2})?\s*\+?\s*(?:years?|yrs?)")
def years_min(text):
    ns = [int(m.group(1)) for m in YEARS.finditer(text or "") if int(m.group(1)) <= 20]
    return min(ns) if ns else None

def band(y):
    if y is None or y == "":
        return ""
    y = int(y)
    return "0-2 years" if y <= 2 else "3-5 years" if y <= 5 else "6+ years"

def find(text):
    t = (text or "").lower()
    return [k for k, rx in RX.items() if rx.search(t)]

def call(url, data=None, timeout=600):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {TOKEN}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def scrape(actor, inp):
    # Runs the actor, waits for it, returns its items. maxTotalChargeUsd caps the spend per run.
    q = urllib.parse.urlencode({"maxTotalChargeUsd": "1", "timeout": "540", "format": "json", "clean": "1"})
    return call(f"{API}/acts/{actor}/run-sync-get-dataset-items?{q}", inp)

def g(d, path, default=""):
    for p in path.split("."):
        if isinstance(d, dict):
            d = d.get(p)
        else:
            return default
    return d if d not in (None, "") else default

def clean_html(s):
    s = re.sub(r"(?i)<\s*(br|/p|/li|/h\d|/div)\s*/?>", "\n", str(s or ""))
    return html.unescape(re.sub("<[^>]+>", " ", s))

def norm(src, it):
    """One job, in one shape, from any of the scrapers (and both Naukri export formats)."""
    if src == "LinkedIn":
        return dict(title=g(it, "title"), company=g(it, "companyName"), location=g(it, "location"),
                    posted=g(it, "postedDate"), url=g(it, "url"), text=clean_html(g(it, "description")), years=None)
    if src == "Naukri":
        locs = it.get("locations") or []
        loc = it.get("city") or (", ".join(l if isinstance(l, str) else l.get("label", "") for l in locs) if isinstance(locs, list) else str(locs))
        desc = it.get("description")
        desc = desc.get("full", "") if isinstance(desc, dict) else desc
        comp = it.get("company")
        comp = comp.get("name", "") if isinstance(comp, dict) else comp
        text = clean_html(desc) + "\n" + str(it.get("qualifications") or "")
        y = it.get("yearsExperienceMin")
        return dict(title=g(it, "title"), company=comp or "", location=loc, posted=it.get("postedAtIso") or it.get("createdDate") or "",
                    url=g(it, "url"), text=text, years=y if isinstance(y, int) else None)
    if src == "Indeed":
        loc = ", ".join(x for x in [g(it, "location.city"), g(it, "location.countryName")] if x)
        return dict(title=g(it, "title"), company=g(it, "employer.name"), location=loc,
                    posted=g(it, "datePublished"), url=g(it, "url") or g(it, "jobUrl"), text=g(it, "description.text"), years=None)
    if src == "Glassdoor":
        age = g(it, "ageInDays", 0)
        try:
            posted = (datetime.date.today() - datetime.timedelta(days=int(age))).isoformat()
        except Exception:
            posted = ""
        return dict(title=g(it, "title"), company=g(it, "employer.name"), location=g(it, "location.name"),
                    posted=posted, url=g(it, "seoUrl") or g(it, "url"), text=clean_html(g(it, "description")), years=None)

def iso(v):
    """Dates arrive as ISO strings or epoch seconds/milliseconds. Return YYYY-MM-DD or ''."""
    v = str(v or "").strip()
    if v.isdigit():
        n = int(v)
        n = n / 1000 if n > 10**11 else n
        try:
            v = datetime.datetime.fromtimestamp(n, datetime.timezone.utc).date().isoformat()
        except Exception:
            return ""
    v = v[:10]
    return "" if v < "2020" else v

def region_of(country):
    return "India" if country == "India" else "US" if country == "United States" else "Rest of world"

def to_row(src, country, it):
    j = norm(src, it)
    title = re.sub(r"\s+", " ", str(j["title"])).strip()
    text = str(j["text"] or "")
    required, optional = split(title + "\n" + text)
    y = j["years"] if j["years"] is not None else years_min(text)
    return dict(title=title, company=re.sub(r"\s+", " ", str(j["company"])).strip(), location=str(j["location"]).strip(),
                country=country, region=region_of(country), source=src, posted=iso(j["posted"]), url=str(j["url"] or ""),
                years=y if y is not None else "", described=len(text) >= MIN_TEXT,
                required=find(required), mentioned=find(title + " " + text))

def clean(rows):
    """Filters: one row per link, one row per title and company, AI product manager roles only."""
    out, links, pairs, why = [], set(), set(), {"not a product manager title": 0, "not an AI role": 0, "duplicate link": 0, "duplicate title and company": 0, "too old": 0}
    cutoff = (datetime.date.today() - datetime.timedelta(days=MAX_AGE_DAYS)).isoformat()
    for r in rows:
        if not ai_title(r["title"]):
            why["not a product manager title"] += 1; continue
        if not ai_role(r):
            why["not an AI role"] += 1; continue
        if r["posted"] and r["posted"] < cutoff:
            why["too old"] += 1; continue
        if r["url"] and r["url"] in links:
            why["duplicate link"] += 1; continue
        key = (re.sub(r"\W+", "", r["title"].lower()), re.sub(r"\W+", "", r["company"].lower()))
        if key in pairs:
            why["duplicate title and company"] += 1; continue
        links.add(r["url"]); pairs.add(key); out.append(r)
    return out, why

def pick(rows):
    """The latest 1,000: each country's newest posts up to its share, then the newest of the rest."""
    rows = sorted(rows, key=lambda r: r["posted"], reverse=True)
    out, used = [], set()
    for c, n in QUOTA.items():
        mine = [r for r in rows if r["country"] == c][:n]
        out += mine; used.update(id(r) for r in mine)
    rest = [r for r in rows if id(r) not in used]
    out += rest[:max(0, KEEP - len(out))]
    return sorted(out, key=lambda r: r["posted"], reverse=True)

def fetch_all():
    tasks = []
    for src, country, actor, build, total in SOURCES:
        n = max(10, math.ceil(total / len(KEYWORDS)))
        for kw in KEYWORDS:
            tasks.append((src, country, actor, build(kw, n), kw))
    def run(t):
        src, country, actor, inp, kw = t
        try:
            return t, scrape(actor, inp)
        except Exception as e:
            print(f"{src} {country} '{kw}': failed ({e}), skipping")
            return t, []
    raw, rows = {}, []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for (src, country, _, _, kw), items in ex.map(run, tasks):
            raw[f"{src} {country}"] = raw.get(f"{src} {country}", 0) + len(items)
            rows += [to_row(src, country, it) for it in items]
    return raw, rows

def load_seed():
    rows = []
    for f in sorted(glob.glob("data/seed/*.json")):
        try:
            rows += json.load(open(f, encoding="utf-8"))
        except Exception as e:
            print("seed", f, "skipped:", e)
    return rows

def main():
    scrape_now = "--no-scrape" not in sys.argv
    if scrape_now and not TOKEN:
        sys.exit("Set APIFY_TOKEN first.")
    raw, rows = fetch_all() if scrape_now else ({}, [])
    seed = load_seed()
    if seed:
        raw["Seed"] = len(seed)
    rows, why = clean(seed + rows)  # seed first: manual runs win ties
    rows = pick(rows)
    print("scraped", raw, "kept", len(rows), "left out", why)
    if len(rows) < MIN_JOBS:
        sys.exit(f"Only {len(rows)} jobs kept, keeping last week's pulse.")
    old = {}
    try:
        o = json.load(open("data/job-pulse.json"))
        if o.get("method") == "required":  # only compare like with like
            old = {s[0]: s[1] for s in o["tech"] + o.get("core", [])}
    except Exception:
        pass
    def shares(sub, names, field="required", flag=False):
        sub = [r for r in sub if r.get("described", True)]
        m = len(sub) or 1
        out = sorted([[k, round(100 * sum(1 for r in sub if k in r[field]) / m)] for k in names], key=lambda x: -x[1])
        if flag:
            for s in out:
                if s[0] in old and s[1] - old[s[0]] >= 5:
                    s.append("rising")
        return out
    count = lambda key: dict(sorted({v: sum(1 for r in rows if r[key] == v) for v in {r[key] for r in rows}}.items(), key=lambda x: -x[1]))
    regions, countries = count("region"), count("country")
    dates = [r["posted"] for r in rows if r["posted"]]
    t = datetime.date.today()
    bands = {}
    for b in ["0-2 years", "3-5 years", "6+ years"]:
        sub = [r for r in rows if band(r["years"]) == b]
        if len(sub) >= 30:
            bands[b] = {"jobs": len(sub), "tech": shares(sub, TECH), "core": shares(sub, CORE)}
    pulse = dict(updated=f"{t.day} {t.strftime('%b %Y')}", date=t.isoformat(), method="required",
                 methodNote="A skill counts only when the job requires it. Nice-to-haves (preferred, good to have, bonus) are not counted. AI PM roles: AI in the title, or the job requires LLMs, generative AI, RAG or agents.",
                 keywords=KEYWORDS, jobs=len(rows), described=sum(1 for r in rows if r["described"]), scraped=sum(raw.values()),
                 postedFrom=min(dates) if dates else "", postedTo=max(dates) if dates else "",
                 bySource=raw, leftOut=why, regions=regions, countries=countries,
                 source=", ".join(sorted({r["source"] for r in rows})),
                 tech=shares(rows, TECH, flag=True), core=shares(rows, CORE, flag=True),
                 mentioned={"tech": shares(rows, TECH, "mentioned"), "core": shares(rows, CORE, "mentioned")},
                 byRegion={gname: {"jobs": regions.get(gname, 0), "tech": shares([r for r in rows if r["region"] == gname], TECH),
                                   "core": shares([r for r in rows if r["region"] == gname], CORE)} for gname in ["India", "US", "Rest of world"] if regions.get(gname)},
                 byExperience=bands)
    pulse["skills"] = pulse["tech"]  # older pages read "skills"
    os.makedirs("data", exist_ok=True)
    json.dump(pulse, open("data/job-pulse.json", "w", encoding="utf-8"), indent=2)
    with open("data/ai-pm-jobs.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["title", "company", "location", "country", "source", "posted", "years_min", "url", "required_skills", "also_mentioned"])
        for r in rows:
            w.writerow([r["title"], r["company"], r["location"], r["country"], r["source"], r["posted"], r["years"], r["url"],
                        "; ".join(r["required"]), "; ".join(k for k in r["mentioned"] if k not in r["required"])])
    print("wrote data/job-pulse.json and data/ai-pm-jobs.csv:", len(rows), "jobs", countries)
    for s in pulse["tech"][:10] + pulse["core"][:5]:
        print(" ", s)

if __name__ == "__main__":
    main()
