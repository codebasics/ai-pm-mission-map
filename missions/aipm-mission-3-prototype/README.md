# Mission 3: Vibe-code the prototype and run the evals

**A working AI prototype on a live link, scored before and after.** Part of the free [Codebasics AI Product Manager Mission Map](../../README.md). About 18 hours.

## The brief

_Shown here with the Retail case pack (AtliQ Mart). The Mission Map page shows it for the industry you pick._

Before AtliQ Mart commits an engineering team, it wants to see your product work. Build a working prototype grounded in AtliQ Mart's return, refund and delivery policies, with all 5 trust states, run it on your golden dataset, and improve it until the score moves.

Pick one industry and keep it for all 4 missions. You carry the same product from discovery to launch:

- [Retail & E-commerce (AtliQ Mart)](../case-packs/retail/)
- [Banking & Finance (AtliQ Bank)](../case-packs/finance/)
- [Healthcare & Insurance (AtliQ Health)](../case-packs/health/)
- [Food Delivery (AtliQ Eats)](../case-packs/food/)
- [HR & People (AtliQ Technologies)](../case-packs/hr/)
- [Manufacturing (AtliQ Hardware)](../case-packs/mfg/)

## You build

A live AI prototype with an eval score, before and after.

## Steps

1. Build the main flow from your PRD in a vibe coding tool, grounded on AtliQ Mart's return, refund and delivery policies
2. Add the 5 trust states: success, low confidence, no answer, hallucination, fallback
3. Run your 30-case golden dataset and log the score
4. Fix the top 2 error types and run the evals again
5. Share a live link and record a 2-minute demo

## What is in the kit

- `case-packs/<industry>/policy.md`: The documents your prototype answers from
- `case-packs/<industry>/tickets.csv`: Real-looking order complaints to test it on
- `templates/eval-log.csv`: Eval log: case, expected, got, pass or fail, error type, version

Templates live in [`../templates`](../templates/). Case packs live in [`../case-packs`](../case-packs/).

## Tools

Lovable, Google AI Studio, Claude Code or Cursor, Supabase (optional), Vercel, n8n or Zapier (optional), Google Sheets for the eval log. Free tiers are enough.

## Learn as you build

- [AI prototyping in 60 minutes for PMs (the build part)](https://www.youtube.com/watch?v=ukybbuEgphI)
- [Build your first AI agent in 20 minutes, no coding](https://www.youtube.com/watch?v=Jekzc6BM5_w)
- [Guidelines for human-AI interaction (Microsoft HAX)](https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/)

## Hand in (to your case study page)

- [ ] A live link to your prototype
- [ ] `eval-log.csv` with v1 and v2 scores
- [ ] A 2-minute demo video

**Stretch:** Add role-based access (each user sees only what they may see), or one action step with n8n or Zapier with a human approval before it runs.

## Show it

- Add everything to your public case study page with a 3-line summary at the top.
- Post on LinkedIn with a 2-minute walkthrough. Tag Codebasics and use #CodebasicsMissionMap.

## Interview questions to practise out loud

- What was your eval score before and after, and what moved it?
- Show me the trust state you are proudest of, and the case that needed it.
- What did the prototype teach you that the PRD did not?
- What would an engineer need to change to take this to production?

## Resume bullet (fill in your numbers)

> Built a working AI prototype for <company> grounded in its <documents>, with 5 trust states, and raised the golden-dataset pass rate from X% to Y% in 2 iterations.

_Why this mission matters:_ A working link beats a deck. Teams at Swiggy and AtliQ now expect PMs to show a prototype before asking for engineering time.

AI can be your tutor and your builder. Every product decision stays yours. No job guarantee: this kit builds real skills and proof of work.
