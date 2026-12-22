# Stage 01: Causal question and estimand

## Purpose
Turn a clinical interest into a precise, answerable causal question, framed as
the randomised trial you would run if you could (target trial emulation).

## Inputs
- A clinical question from the PI.
- Background literature (the agent may search and summarise).

## Steps
1. **State the question in PICO-T form**: Population, Intervention (treatment
   strategy), Comparator, Outcome, Time horizon.
2. **Write the target-trial table** (`templates/causal_question.yaml`):
   eligibility, treatment strategies, assignment, time zero, follow-up,
   outcome, causal contrast, analysis plan sketch.
3. **Choose the estimand**: ATE, ATT or ATC; risk difference, risk ratio,
   mean difference or hazard-based; intention-to-treat analogue vs
   per-protocol analogue. Name intercurrent events and how each is handled
   (ICH E9(R1) strategies: treatment-policy, hypothetical, composite,
   while-on-treatment, principal stratum).
4. **List what would make the question unanswerable** in observational data
   (no comparator group, treatment always given by indication, outcome not
   recorded).
5. **Pre-register** if appropriate (OSF, ClinicalTrials.gov for observational,
   ENCEPP/EU PAS).

## Outputs
Written by `acer`:
- `estimand.json`, and `question.yaml` (a copy of the file set in `question.file`)

Prepared by the team, with the agent drafting:
- the question file itself, from `templates/causal_question.yaml`
- `literature_summary.md` (known confounders, prior effect estimates, known
  effect modifiers; each claim cited)

## Gate 01 (human: PI)
- [ ] Treatment strategies are well defined (dose, timing, duration, a
      realistic intervention).
- [ ] Time zero aligns eligibility, treatment assignment and start of follow-up.
- [ ] Estimand is named including scale and horizon.
- [ ] Outcome is measurable in all intended datasets.

## Agent notes
- Ask clarifying questions rather than guessing the comparator.
- Draft two or three candidate estimands with trade-offs; let the PI choose.
- Literature: extract confounders and effect modifiers into a table you can
  reuse in stage 05.
- The engine estimates ATE or ATT. If the PI chooses an ATC, a hazard ratio or a
  per-protocol contrast, say that it needs separate code, planned in the SAP.

## Pitfalls
- "Effect of obesity" style exposures with no well-defined intervention.
- Prevalent-user designs (use new-user / active-comparator designs).
- Time zero after treatment start → immortal time bias.
