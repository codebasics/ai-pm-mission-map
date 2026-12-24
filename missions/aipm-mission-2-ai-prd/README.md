# Mission 2: Write the AI PRD and eval plan

**A spec engineers can build from, with evals that prove quality.** Part of the free [Codebasics AI Product Manager Mission Map](../../README.md). About 16 hours.

## The brief

_Shown here with the Retail case pack (AtliQ Mart). The Mission Map page shows it for the industry you pick._

Leadership at AtliQ Mart approved your opportunity. Now engineering needs a spec. Write an AI PRD for it: the context pipeline, failure modes and guardrails, the metrics, and a golden dataset that defines what good looks like, grounded in AtliQ Mart's return, refund and delivery policies.

Pick one industry and keep it for all 4 missions. You carry the same product from discovery to launch:

- [Retail & E-commerce (AtliQ Mart)](../case-packs/retail/)
- [Banking & Finance (AtliQ Bank)](../case-packs/finance/)
- [Healthcare & Insurance (AtliQ Health)](../case-packs/health/)
- [Food Delivery (AtliQ Eats)](../case-packs/food/)
- [HR & People (AtliQ Technologies)](../case-packs/hr/)
- [Manufacturing (AtliQ Hardware)](../case-packs/mfg/)

## You build

An AI PRD, a system sketch and a 30-case golden dataset.

## Steps

1. Write the PRD problem, users, scope and what is out of scope
2. Design the context pipeline: inputs, sources, model, outputs, human in the loop
3. List 5+ failure modes with a guardrail for each
4. Define the north star, 3 quality metrics and 2 trust signals
5. Build a 30-case golden dataset from AtliQ Mart's return, refund and delivery policies with pass or fail rules

## What is in the kit

- `case-packs/<industry>/policy.md`: AtliQ Mart's return, refund and delivery policies, the source your AI must stay grounded in
- `templates/ai-prd-template.md`: AI PRD template with every section a reviewer will look for
- `templates/golden-dataset.csv`: Golden dataset starter with 5 example rows and the columns to fill

Templates live in [`../templates`](../templates/). Case packs live in [`../case-packs`](../case-packs/).

## Tools

AI PRD template, Claude Projects or ChatGPT for drafting, Google Docs or Notion, Google Sheets or Excel. Free tiers are enough.

## Learn as you build

- [Errors and graceful failure (People + AI Guidebook)](https://pair.withgoogle.com/chapter/errors-failing/)
- [AI evals: everything you need to know](https://hamel.dev/blog/posts/evals-faq/)

## Hand in (to your case study page)

- [ ] `ai-prd.md` from the template
- [ ] A system sketch (image)
- [ ] `golden-dataset.csv` with 30 cases

**Stretch:** Ask an engineer friend (or Claude as one) to review the PRD. Show the questions they asked and how you changed it. Prompt to use: Here is my AI PRD draft. Review it like a senior AI engineer. List every place it is vague, every failure mode it misses, and every decision I left to engineering that a PM should make.

## Show it

- Add everything to your public case study page with a 3-line summary at the top.
- Post on LinkedIn with a 2-minute walkthrough. Tag Codebasics and use #CodebasicsMissionMap.

## Interview questions to practise out loud

- What did your PRD say should happen when the AI is unsure?
- How did you pick the 30 cases in your golden dataset?
- Which metric would you watch in week 1 after launch, and why?
- What did you decide yourself, and what did you leave to engineering?

## Resume bullet (fill in your numbers)

> Wrote an AI PRD for <company> with a context pipeline, 5 failure modes and guardrails, and a 30-case golden dataset defining quality before build.

_Why this mission matters:_ Hiring managers ask for the PRD and the eval plan more than any other artefact. Most candidates show a PRD. Few show evals.

AI can be your tutor and your builder. Every product decision stays yours. No job guarantee: this kit builds real skills and proof of work.
