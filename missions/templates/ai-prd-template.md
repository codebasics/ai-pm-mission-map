# AI PRD: <product name>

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
