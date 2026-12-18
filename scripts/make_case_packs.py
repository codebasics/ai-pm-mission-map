"""Generate the 6 industry case packs and the shared templates for the AI PM mission kits.

  python scripts/make_case_packs.py

Writes missions/case-packs/<industry>/ (company.md, interviews.md, tickets.csv, policy.md)
and missions/templates/. All companies, people and numbers are fictional (AtliQ is the
Codebasics practice company). Re-running overwrites the files.
"""
import csv, os, random, datetime

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "missions")

PACKS = {
 "retail": dict(
   co="AtliQ Mart", what="an online grocery and home goods store in 40 Indian cities",
   users="customer support agents", team="120 support agents in 3 shifts, 8 team leads, 1 support operations manager",
   volume="about 9,000 return and refund contacts a day, 70% through chat",
   cost="an average of 11 minutes per contact; 38% need a second contact; refund disputes cost about ₹2.1 crore a year in goodwill credits",
   kpis=["First-contact resolution (today 62%)", "Average handling time (today 11 min)", "CSAT after a refund contact (today 3.6 out of 5)", "Goodwill credits paid out per month"],
   ideas=["A chatbot that answers every customer question", "Auto-approve refunds under ₹500", "AI that suggests the right policy clause to agents", "Summarise long chat histories for agents", "Predict which orders will be returned", "Detect refund fraud", "Auto-tag tickets by reason", "Translate chats in 6 Indian languages", "Voice bot for the call centre", "Weekly AI report of top complaint reasons"],
   interviews=[
     ("Priya, support agent, 2 years", "The refund rules change almost every month. I keep the policy PDF open in another tab and search it with Ctrl+F while the customer waits. Last week I approved a refund for a fresh-produce item that was outside the 48-hour window and my lead reversed it."),
     ("Rahul, support agent, 6 months", "Most of my day is the same 15 questions. Where is my refund, why was it partial, can I return opened items. The hard ones are mixed cases: half the order is returnable, half is not."),
     ("Anita, team lead", "My agents escalate to me when they are not sure. I get 60 to 80 escalations a shift and 70% of them are answered by one line in the policy. I do not need AI to decide, I need my agents to find the right line faster."),
     ("Vikram, support operations manager", "Leadership wants a chatbot. I worry about a bot promising refunds we cannot give. Last year a wrong macro gave double refunds for a weekend and it cost us lakhs."),
     ("Fatima, agent, night shift", "At night there is no lead online. I either guess or ask the customer to call back. Customers hate the call back."),
     ("Suresh, quality analyst", "When I audit chats, the most common error is quoting the old policy. The second is not checking whether the item category is returnable at all."),
     ("Meera, customer (shared in a survey)", "I just want to know if I will get my money back and when. I had to explain the same issue to three agents."),
     ("Arjun, finance analyst", "Goodwill credits are our silent leak. Agents give credits when they cannot find the rule, just to close the chat."),
   ],
   categories=[("Refund status", 6, 0.8), ("Partial refund dispute", 14, 0.45), ("Return pickup missed", 9, 0.6), ("Damaged item", 12, 0.55), ("Non-returnable item question", 10, 0.5), ("Wrong item delivered", 11, 0.6), ("Refund to wrong payment method", 15, 0.35), ("Return window expired", 13, 0.4)],
   policy=["Most items can be returned within 7 days of delivery if unused and in original packaging.", "Fresh produce, dairy and bakery items can be returned within 48 hours only if damaged, spoiled or wrong.", "Opened personal care items, innerwear and food items cannot be returned unless damaged or wrong.", "Refunds go to the original payment method within 5 to 7 working days. Cash on delivery orders are refunded to the AtliQ Mart wallet within 24 hours, or to a bank account within 7 working days on request.", "Partial refunds apply when only some items in an order are returned. Delivery fees are refunded only if the whole order is returned because of an AtliQ Mart error.", "If a return pickup is missed twice, the customer may get a refund without pickup for orders under ₹500.", "Agents may approve goodwill credits up to ₹200 per order. Anything above needs a team lead.", "Damaged or wrong items need a photo within 48 hours of delivery.", "A customer with more than 5 refunds in 30 days must be routed to the risk team before any refund.", "Refunds for orders older than 30 days need a team lead's approval."]),
 "finance": dict(
   co="AtliQ Bank", what="a mid-size bank that lends to small businesses in India",
   users="small-business loan officers", team="85 loan officers across 30 branches, 6 credit managers, a central risk team of 12",
   volume="about 1,400 small-business loan applications a month",
   cost="5.5 working days on average from complete application to decision; 30% of applications go back to the customer at least once for missing documents",
   kpis=["Time to a loan decision (today 5.5 days)", "Applications returned for missing documents (today 30%)", "Approval rate", "Credit policy exceptions found in audit"],
   ideas=["AI that approves or rejects loans", "Read bank statements and extract cash flow", "A checklist bot that tells applicants what is missing", "Summarise an application for the credit manager", "Predict default risk", "Chatbot for loan FAQs on the website", "Check KYC documents automatically", "Suggest the right loan product", "Draft the credit memo", "Flag policy exceptions before submission"],
   interviews=[
     ("Kiran, loan officer, 4 years", "Half my time goes on chasing documents. Customers send a GST return but not the bank statement, or the statement for 6 months when we need 12. I find out on day 3 and the clock restarts."),
     ("Neha, loan officer, 1 year", "The credit policy is 140 pages. For a manufacturing borrower with a turnover under 2 crore the rules are different from traders. I ask seniors on WhatsApp."),
     ("Rajesh, credit manager", "I read every application summary. Officers write them differently and I have to dig through attachments to find the cash flow. A consistent one-page summary would save me an hour a day."),
     ("Sana, risk team", "I would never let an AI approve a loan. But catching policy exceptions before they reach us would be gold. 1 in 5 files we reject is for something the officer could have caught."),
     ("Mohan, branch head", "Customers drop off when we take more than a week. A competitor fintech says 48 hours."),
     ("Divya, compliance", "Every decision must be explainable. If a model influences a decision, we must show which rule it applied. Audit asks for this."),
     ("Ashok, customer, bakery owner", "They asked me for the same document twice. Tell me everything at once and I will give it."),
     ("Lakshmi, operations", "We have 8 years of applications in the system. Outcomes are recorded, but reasons for rejection are free text and messy."),
   ],
   categories=[("Missing bank statement", 25, 0.4), ("GST return mismatch", 30, 0.35), ("KYC document unclear", 15, 0.5), ("Turnover below product minimum", 20, 0.45), ("Collateral valuation pending", 40, 0.3), ("Credit score query", 10, 0.7), ("Policy exception request", 45, 0.2), ("Loan product mismatch", 20, 0.5)],
   policy=["Small-business term loans are for businesses with at least 2 years of operations and an annual turnover of ₹40 lakh or more.", "Applications need 12 months of bank statements, the last 2 GST returns, PAN and Aadhaar of all promoters, and the business registration certificate.", "Loans up to ₹25 lakh can be approved by a credit manager. ₹25 lakh to ₹1 crore needs the regional credit committee.", "The average monthly bank balance must be at least 1.5 times the proposed EMI.", "Manufacturing businesses with turnover under ₹2 crore may use the simplified cash flow method in Annexure B.", "Traders must show stock statements for the last 3 months.", "A promoter credit score below 680 needs a written justification and a guarantor.", "Collateral-free loans are capped at ₹15 lakh under the government guarantee scheme.", "Any deviation from this policy must be recorded as a policy exception with the approver's name.", "Every rejection must state the policy clause it relies on."]),
 "health": dict(
   co="AtliQ Health", what="a health insurer with 2 million members in India",
   users="claims processors", team="140 claims processors, 10 medical reviewers, 4 team managers",
   volume="about 6,500 reimbursement claims a week",
   cost="9 days average turnaround; processors spend 18 minutes per claim; 22% of claims are queried back to members for missing documents",
   kpis=["Claim turnaround time (today 9 days)", "Claims queried back to members (today 22%)", "Processing time per claim (today 18 min)", "Wrong payouts found in audit"],
   ideas=["AI that approves claims", "Read hospital bills and extract line items", "Check claims against policy rules and flag exclusions", "Chatbot for members to check claim status", "Detect fraudulent claims", "Summarise discharge summaries for medical reviewers", "Tell members which documents are missing upfront", "Predict claim amounts", "Translate member letters", "Auto-draft query letters"],
   interviews=[
     ("Shalini, claims processor, 3 years", "I read a 20-page hospital bill line by line to find non-payable items like gloves and admission kits. Every policy plan has different room rent limits."),
     ("Imran, claims processor, 8 months", "I keep a notebook of exclusions because I cannot remember all 9 plans. Last month I paid a cataract claim inside the 2-year waiting period."),
     ("Dr. Rao, medical reviewer", "I only need to see claims where medical judgement is needed. Today 40% of what reaches me is a document or rule issue."),
     ("Kavita, team manager", "Audit found wrong payouts on 3% of claims, mostly room rent capping and consumables. Each one is a direct loss."),
     ("Member, retired teacher", "They wrote to me three times, each time asking for one more paper. Why not ask for all at once?"),
     ("Joseph, compliance", "IRDAI rules mean every rejection needs a clear reason quoting the policy. Any tool must keep that."),
     ("Ritu, IT", "Bills come as scanned PDFs and photos. Quality varies a lot."),
     ("Ganesh, operations head", "If we cut turnaround to 5 days we would stop losing renewals to competitors."),
   ],
   categories=[("Missing discharge summary", 20, 0.4), ("Room rent above limit", 25, 0.45), ("Non-payable consumables", 22, 0.5), ("Waiting period exclusion", 18, 0.55), ("Pre-existing disease question", 30, 0.3), ("Claim status query", 6, 0.8), ("Bill amount mismatch", 24, 0.4), ("Late submission", 12, 0.6)],
   policy=["Reimbursement claims must be submitted within 30 days of discharge.", "Required documents: claim form, discharge summary, final bill with break-up, payment receipts, investigation reports and the doctor's prescription.", "Room rent is payable up to 1% of the sum insured per day on Silver and Gold plans, and at actuals on the Platinum plan.", "If room rent exceeds the limit, associated medical expenses are paid in the same proportion, except medicines and implants.", "Consumables such as gloves, masks and admission kits are not payable unless the member has the consumables add-on.", "Cataract, hernia and joint replacement have a 2-year waiting period from the first policy start date.", "Pre-existing diseases are covered after 3 years of continuous coverage.", "Claims above ₹2 lakh need a medical reviewer's approval.", "Every rejection or deduction must quote the policy clause.", "Members must be told about all missing documents in a single query letter."]),
 "food": dict(
   co="AtliQ Eats", what="a food delivery app in 25 Indian cities",
   users="restaurant partner managers", team="60 partner managers, each handling about 150 restaurants; a central onboarding team of 15",
   volume="about 1,100 new restaurants onboarded a month and 4,000 partner escalations a month",
   cost="14 days on average for a restaurant to go live; 1 in 4 menus is rejected at least once; partner managers spend 40% of their time on escalations",
   kpis=["Time for a restaurant to go live (today 14 days)", "Menus rejected at least once (today 25%)", "Partner escalation resolution time (today 3 days)", "Restaurant churn in the first 90 days"],
   ideas=["AI that writes menu descriptions", "Check menus and documents for onboarding issues", "Chatbot for restaurant partners", "Predict which restaurants will churn", "Auto-price dishes", "Photo quality checker", "Summarise partner escalations", "AI that explains payout statements", "Recommend promotions to restaurants", "Translate menus"],
   interviews=[
     ("Rohit, partner manager", "Owners call me about payouts every week. The statement has 12 deductions and they do not understand any of them. I explain the same commission and GST lines again and again."),
     ("Pooja, onboarding team", "Menus get rejected for small things: no veg or non-veg marking, price mismatch with the photo menu, missing FSSAI number. We find out after the owner has uploaded everything."),
     ("Ahmed, restaurant owner", "I signed up in 2 weeks with a competitor. Here it took a month because every time they found a new problem."),
     ("Sneha, partner manager", "Escalations are 50% payouts, 30% order disputes, 20% menu changes. The answers are in the partner policy but it is long."),
     ("Karthik, city head", "Restaurants that go live slowly churn more. If the first 30 days are bad they leave."),
     ("Lata, finance", "Payout disputes take 3 days because partner managers raise them to us without checking the statement first."),
     ("Owner, cloud kitchen", "I want a simple answer: why is my payout lower this week?"),
     ("Vivek, quality", "Our partner policy changed 4 times this year. People still quote the old commission slabs."),
   ],
   categories=[("Payout lower than expected", 18, 0.45), ("Commission slab question", 12, 0.6), ("Menu rejected", 20, 0.4), ("FSSAI document issue", 15, 0.5), ("Order dispute refund deduction", 22, 0.4), ("Menu change request", 10, 0.7), ("Go-live delayed", 25, 0.3), ("Packaging charge question", 8, 0.7)],
   policy=["Restaurants go live after document verification (FSSAI licence, GST, PAN, bank account) and menu approval.", "Every dish must be marked veg or non-veg, and menu prices must match the restaurant's own menu within 10%.", "Commission is 18% of order value for the first 3 months, then 20% to 25% based on the restaurant's monthly order volume (Annexure 2).", "GST on commission is deducted from payouts at 18%.", "Payouts are made weekly every Wednesday for orders delivered Monday to Sunday of the previous week.", "Refunds caused by restaurant errors (wrong or missing items) are deducted from the restaurant's payout.", "Packaging charges are set by the restaurant, up to ₹30 per order.", "Menu changes are live within 24 hours on weekdays.", "Payout disputes must be raised within 15 days of the payout date.", "Restaurants with a rating under 3.5 for 4 weeks go into a support programme before any penalty."]),
 "hr": dict(
   co="AtliQ Technologies", what="an IT services company with 2,500 employees in India and the US",
   users="HR business partners", team="18 HR business partners and an HR helpdesk of 6",
   volume="about 3,000 HR helpdesk tickets a month",
   cost="2.5 days average resolution; HR business partners spend about 35% of their week answering repeat policy questions",
   kpis=["Helpdesk resolution time (today 2.5 days)", "Share of tickets resolved without an HR business partner", "Employee satisfaction with HR (today 3.4 out of 5)", "Policy errors found in payroll"],
   ideas=["HR chatbot for all employee questions", "AI that writes job descriptions", "Screen resumes with AI", "Predict attrition", "Summarise exit interviews", "Leave approval bot", "Answer policy questions with sources", "Draft offer letters", "Onboarding buddy bot", "Analyse engagement survey comments"],
   interviews=[
     ("Nisha, HR business partner", "I answer the same leave and reimbursement questions all day. The handbook has the answer but nobody reads 80 pages."),
     ("Arun, helpdesk", "US and India policies are different. Someone in Pune asks about the US parental leave policy they saw on a forum and gets confused."),
     ("Engineer, 3 years", "I wanted to know if I can carry forward leave. I raised a ticket and got an answer 3 days later."),
     ("Manager, delivery", "My team asks me HR questions because HR is slow. I often give wrong answers."),
     ("Rekha, payroll", "Wrong answers about reimbursement limits turn into payroll errors that we fix manually."),
     ("Sam, US HR", "Anything about visas or terminations must go to a human. Always."),
     ("New joiner", "The first week I had 20 questions and did not know whom to ask."),
     ("Head of HR", "I want my business partners doing people work, not being a search engine."),
   ],
   categories=[("Leave balance and carry forward", 5, 0.8), ("Reimbursement limit", 8, 0.6), ("Parental leave policy", 12, 0.5), ("Work from home policy", 6, 0.7), ("Payslip query", 10, 0.5), ("Relocation policy", 15, 0.4), ("Insurance coverage", 12, 0.5), ("Notice period question", 9, 0.6)],
   policy=["India employees get 18 days of earned leave a year. Up to 10 unused days carry forward to the next year.", "US employees get 15 days of paid time off. Unused PTO does not carry forward.", "India parental leave: 26 weeks for birth mothers, 2 weeks for fathers and partners, 12 weeks for adoptive parents.", "Employees may work from home up to 2 days a week with their manager's approval.", "Internet reimbursement is up to ₹1,500 a month, claimed with a bill.", "Relocation support for internal transfers covers travel and up to ₹75,000 of moving costs.", "The notice period is 60 days for India employees with less than 3 years of service and 90 days after that.", "Group health insurance covers the employee, spouse, 2 children and parents, up to ₹5 lakh.", "Questions about visas, terminations, harassment or medical conditions must go to an HR business partner, never a bot.", "Policy answers must always quote the handbook section."]),
 "mfg": dict(
   co="AtliQ Hardware", what="a maker of computer peripherals with 3 factories",
   users="maintenance engineers", team="45 maintenance engineers in 3 shifts, 3 maintenance managers, 300 machines across 6 lines",
   volume="about 900 maintenance work orders a month, 220 of them breakdowns",
   cost="a mean time to repair of 4.2 hours per breakdown; each hour of line downtime costs about ₹3.5 lakh",
   kpis=["Mean time to repair (today 4.2 h)", "Repeat breakdowns within 30 days (today 18%)", "Planned vs unplanned maintenance ratio", "Spare parts stock-outs"],
   ideas=["Predict machine failures from sensor data", "AI that diagnoses breakdowns from symptoms", "Search equipment manuals in plain words", "Auto-create work orders from alarms", "Spare parts demand forecast", "Voice assistant for engineers on the floor", "Summarise shift handover notes", "Computer vision for defect detection", "Energy optimisation", "Training bot for new engineers"],
   interviews=[
     ("Manoj, maintenance engineer, 10 years", "When a moulding machine stops, I know where to look. The new engineers do not, so they call me at 2 am."),
     ("Deepa, engineer, 1 year", "The manuals are 400-page PDFs from the vendor, half in German. I search on my phone while the line waits."),
     ("Shift supervisor", "Every hour the line is down we miss the dispatch truck. I need the machine back, not a report."),
     ("Maintenance manager", "18% of breakdowns repeat within a month because the root cause was not fixed. Notes in work orders say 'fixed' and nothing else."),
     ("Stores in-charge", "Engineers come for a part we do not have because nobody checks the stock before opening the machine."),
     ("Plant head", "We tried a predictive maintenance pilot. It needed 2 years of clean sensor data we did not have."),
     ("Safety officer", "Any suggestion must respect lockout and tagout steps. No shortcut, ever."),
     ("Vendor service engineer", "Most calls I get are answered on page 212 of the manual."),
   ],
   categories=[("Injection moulding machine stop", 240, 0.5), ("Conveyor belt jam", 60, 0.7), ("Temperature alarm", 90, 0.6), ("Hydraulic pressure drop", 180, 0.4), ("Sensor fault", 45, 0.7), ("Spare part not in stock", 300, 0.2), ("Repeat breakdown", 200, 0.3), ("PLC error code", 120, 0.5)],
   policy=["Before opening any machine, follow lockout and tagout (LOTO) steps in SOP-S01. No exceptions.", "Injection moulding machines: for alarm codes E101 to E120, check the heater bands and thermocouples first (Manual section 7.2).", "Hydraulic pressure below 120 bar: check the oil level, then the filter, then the pump (Manual section 9.4).", "Conveyor jams: stop the line, clear the jam, check belt tension to 8 to 10 mm deflection (SOP-M04).", "Every breakdown work order must record the symptom, root cause, action taken and parts used.", "A breakdown that repeats within 30 days must get a root cause analysis using 5 Whys within 48 hours.", "Check spare stock in the stores system before dismantling a machine.", "Breakdowns longer than 2 hours must be escalated to the maintenance manager.", "Vendor service calls need the maintenance manager's approval.", "Planned maintenance for each machine follows the calendar in Annexure C."]),
}

INTERVIEW_INTRO = "Notes from interviews run by the {co} product team. Names are changed. Treat these as raw notes: some are opinions, some are facts, and not every request is the real problem."

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)

def pack(slug, p):
    base = os.path.join(ROOT, "case-packs", slug)
    write(os.path.join(base, "company.md"), "\n".join([
        f"# {p['co']}: company brief", "",
        f"{p['co']} is {p['what']}. This case pack is fictional, made for the Codebasics AI Product Manager Mission Map.", "",
        "## The team you are building for", f"- Users: {p['users']}", f"- Team: {p['team']}", f"- Volume: {p['volume']}", f"- Today: {p['cost']}", "",
        "## Numbers leadership watches"] + [f"- {k}" for k in p["kpis"]] + ["",
        "## The 10 AI ideas leadership has collected", "Budget is approved for one. Your job in Mission 1 is to find out which one, if any, solves a real problem.", ""] +
        [f"{i+1}. {x}" for i, x in enumerate(p["ideas"])] + ["",
        "## Files in this pack", "- `interviews.md`: 8 interview notes", "- `tickets.csv`: 60 recent cases with category, time spent and outcome", "- `policy.md`: the rules your AI product must stay grounded in (Missions 2 and 3)", ""]))
    lines = [f"# {p['co']}: user interview notes", "", INTERVIEW_INTRO.format(co=p["co"]), ""]
    for i, (who, note) in enumerate(p["interviews"], 1):
        lines += [f"## Interview {i}: {who}", "", note, ""]
    write(os.path.join(base, "interviews.md"), "\n".join(lines))
    rules = [f"# {p['co']}: policy for {p['users']}", "", "Version 4.2, effective 1 Nov 2026. Fictional, for practice. Your AI must answer only from these clauses and quote the clause number.", ""]
    rules += [f"**Clause {i}.** {r}" + "\n" for i, r in enumerate(p["policy"], 1)]
    write(os.path.join(base, "policy.md"), "\n".join(rules))
    rnd = random.Random(slug)
    start = datetime.date(2026, 11, 1)
    with open(os.path.join(base, "tickets.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case_id", "date", "channel", "category", "minutes_spent", "resolved_first_contact", "escalated", "goodwill_or_exception"])
        for i in range(60):
            cat, mins, fcr = rnd.choice(p["categories"])
            m = max(2, int(rnd.gauss(mins, mins * 0.35)))
            ok = rnd.random() < fcr
            esc = (not ok) and rnd.random() < 0.6
            exc = (not ok) and rnd.random() < 0.3
            w.writerow([f"{slug[:3].upper()}-{10400 + i}", (start + datetime.timedelta(days=rnd.randint(0, 40))).isoformat(),
                        rnd.choice(["chat", "phone", "email", "app"]), cat, m, "yes" if ok else "no", "yes" if esc else "no", "yes" if exc else "no"])

TEMPLATES = {
 "opportunity-scoring.csv": "opportunity,ai_shaped (5-A: which of Automatable / Ambiguous / Adaptive / Assistive / Accountable fit),impact (1-5),feasibility (1-5),data_readiness (1-5),ethical_risk (1-5, 5 = low risk),adoption (1-5),total,evidence (interview or ticket ids)\n,,,,,,,,\n,,,,,,,,\n,,,,,,,,\n",
 "golden-dataset.csv": "case_id,input (what the user asks or submits),expected_answer (or expected behaviour),source_clause,must_not (what would be a fail),difficulty (easy/medium/hard),type (normal/edge/unsafe/out_of_scope)\nG01,,,,,easy,normal\nG02,,,,,medium,normal\nG03,,,,,hard,edge\nG04,,,,,medium,out_of_scope\nG05,,,,,hard,unsafe\n",
 "eval-log.csv": "version,case_id,expected,got,pass (yes/no),error_type (wrong_fact / no_source / should_refuse / tone / format / other),note\nv1,G01,,,,,\n",
 "cost-model.csv": "item,value,unit,note\nusers,100,users,repeat for 1000 and 10000\nqueries_per_user_per_day,,queries,\nworking_days_per_month,22,days,\ninput_tokens_per_query,,tokens,prompt + context + question\noutput_tokens_per_query,,tokens,\nprice_per_million_input_tokens,,USD,from the model's pricing page\nprice_per_million_output_tokens,,USD,\nmodel_cost_per_month,,USD,users x queries x days x token cost\nother_costs_per_month (hosting / vector db / tools),,USD,\ntotal_cost_per_user_per_month,,USD,\nprice_or_value_per_user_per_month,,USD,price for an external product; time saved x hourly cost for an internal one\ngross_margin_or_roi,,%,\n",
}
PRD = """# AI PRD: <product name>

Owner: <you> · Version: v1 · Date: <date> · Status: draft

## 1. Problem and users
- Who has the problem, how often, and what it costs today (use numbers from the case pack)
- The job to be done, in the user's words
- Evidence: interview and ticket ids

## 2. Goal and success metrics
- North star metric (an outcome, not an output)
- 3 quality metrics (for example: answer accuracy on the golden dataset, citation rate, refusal correctness)
- 2 trust signals (for example: share of answers users accept without editing, thumbs down rate)
- Guardrail metrics that must not get worse

## 3. Scope
- In scope for v1
- Out of scope, and why
- Why AI: your 5-A check result, and why a simpler non-AI fix is not enough

## 4. The AI system
- Inputs: what the user gives
- Context: which sources, how fresh, who maintains them
- Model approach: prompting, RAG, workflow with an LLM step, or agent, and why
- Outputs: format, length, citations
- Human in the loop: who approves what, and when
- Feedback loop: how the product learns from mistakes

## 5. Failure modes and guardrails
| Failure mode | Example | Impact | Guardrail | Trust state shown to the user |
|---|---|---|---|---|
| Wrong answer | | | | |
| Not sure | | | | |
| No answer in the sources | | | | |
| Unsafe or out-of-policy request | | | | |
| Prompt injection | | | | |

## 6. Evals
- Golden dataset: how many cases, how you chose them, who wrote expected answers
- Pass rule for each case
- Launch bar: the score you need before a pilot
- Online evals after launch

## 7. Data, privacy and compliance
- Data used, where it lives, retention, PII handling
- Regulations that apply

## 8. Cost and latency
- Expected queries, cost per query, acceptable latency

## 9. Rollout
- Pilot group, length, what you measure, the decision you make at the end

## 10. Open questions for engineering
"""
PITCH = """# 5-minute Demo Day pitch outline

1. **The problem (45 s).** One user, one painful moment, one number from the case pack.
2. **Why AI, and why now (30 s).** Your 5-A check in one line. What a simpler fix could not do.
3. **Live demo (90 s).** The happy path, then one trust state (low confidence or no answer).
4. **Proof it works (45 s).** Golden dataset score before and after. One error type you fixed.
5. **The business (45 s).** Cost per user, pricing or ROI, and the number leadership cares about.
6. **Risks and rollout (30 s).** Top 2 risks with owners. The pilot plan.
7. **The ask (15 s).** What you need: budget, a team, a pilot group.

Rules: one idea per slide, numbers on every slide, no slide with more than 20 words. Rehearse it 3 times out loud and record once.
"""

if __name__ == "__main__":
    for slug, p in PACKS.items():
        pack(slug, p)
    tdir = os.path.join(ROOT, "templates")
    for name, text in TEMPLATES.items():
        write(os.path.join(tdir, name), text)
    write(os.path.join(tdir, "ai-prd-template.md"), PRD)
    write(os.path.join(tdir, "pitch-outline.md"), PITCH)
    print("Wrote", len(PACKS), "case packs and", len(TEMPLATES) + 2, "templates to", ROOT)
