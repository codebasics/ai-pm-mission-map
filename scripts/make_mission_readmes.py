"""Write each mission kit's README.md from content/mission-map.yaml, so the kits never drift from the map.

  python scripts/make_mission_readmes.py
"""
import os, re, yaml
D = yaml.safe_load(open("content/mission-map.yaml", encoding="utf-8"))
PACKS = {"retail": "Retail & E-commerce (AtliQ Mart)", "finance": "Banking & Finance (AtliQ Bank)", "health": "Healthcare & Insurance (AtliQ Health)",
         "food": "Food Delivery (AtliQ Eats)", "hr": "HR & People (AtliQ Technologies)", "mfg": "Manufacturing (AtliQ Hardware)"}
HANDIN = {
 "M1": ["`journey-map` (a photo of paper is fine) with the highest-effort step marked", "`opportunity-scoring.csv` filled for 3 opportunities", "`opportunity-statement.md`: one page"],
 "M2": ["`ai-prd.md` from the template", "A system sketch (image)", "`golden-dataset.csv` with 30 cases"],
 "M3": ["A live link to your prototype", "`eval-log.csv` with v1 and v2 scores", "A 2-minute demo video"],
 "M4": ["`cost-model.csv` at 100, 1,000 and 10,000 users", "A one-page strategy and rollout plan", "A risk register (6 risks)", "A 5-minute pitch recording"],
}
EX = {"co": "AtliQ Mart", "users": "customer support agents", "workflow": "handling return and refund requests", "docs": "return, refund and delivery policies", "ticket": "order complaints", "kpi": "first-contact resolution"}
gen = lambda s: re.sub(r"\{(co|users|workflow|docs|ticket|kpi)\}", lambda m: EX[m.group(1)], s)
for i, m in enumerate(D["missions"], 1):
    L = [f"# Mission {i}: {m['title']}", "", f"**{m['hook']}.** Part of the free [Codebasics AI Product Manager Mission Map](../../README.md). About {m['hours']} hours.", "",
         "## The brief", "", "_Shown here with the Retail case pack (AtliQ Mart). The Mission Map page shows it for the industry you pick._", "", gen(m["scenario"]), "",
         "Pick one industry and keep it for all 4 missions. You carry the same product from discovery to launch:", ""]
    L += [f"- [{v}](../case-packs/{k}/)" for k, v in PACKS.items()]
    L += ["", f"## You build", "", m["youBuild"] + ".", "", "## Steps", ""] + [f"{j}. {gen(b)}" for j, b in enumerate(m["build"], 1)]
    L += ["", "## What is in the kit", ""] + [f"- `{d['file'].replace('{slug}', '<industry>')}`: {gen(d['what'])}" for d in m["datasets"]]
    L += ["", "Templates live in [`../templates`](../templates/). Case packs live in [`../case-packs`](../case-packs/).", "",
          "## Tools", "", ", ".join(m["stack"]) + ". Free tiers are enough.", "",
          "## Learn as you build", ""] + [f"- [{l['title']}]({l['url']})" for l in m.get("learn", [])]
    L += ["", "## Hand in (to your case study page)", ""] + [f"- [ ] {x}" for x in HANDIN[m["code"]]]
    L += ["", f"**Stretch:** {m['stretch']}", "", "## Show it", "", "- Add everything to your public case study page with a 3-line summary at the top.",
          "- Post on LinkedIn with a 2-minute walkthrough. Tag Codebasics and use #CodebasicsMissionMap.", "",
          "## Interview questions to practise out loud", ""] + [f"- {q}" for q in m["interview"]]
    L += ["", "## Resume bullet (fill in your numbers)", "", "> " + m["bullet"].replace("{co}", "<company>").replace("{users}", "<users>").replace("{docs}", "<documents>").replace("{kpi}", "<key metric>"), "",
          f"_Why this mission matters:_ {m['insight']}", "", "AI can be your tutor and your builder. Every product decision stays yours. No job guarantee: this kit builds real skills and proof of work.", ""]
    d = os.path.join("missions", m["repo"]); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "README.md"), "w", encoding="utf-8").write("\n".join(L))
    print("wrote", d)
