# Structuring causal discovery and causal inference

This page explains how to structure a study so that causal discovery and causal
inference support each other. It is written for two readers:

- **Researchers** can read it from start to finish. It assumes no specialised
  knowledge; terms are defined in the [glossary](background/glossary.md).
- **AI agents** should follow it as a procedure. Each step gives its inputs, what
  to do, what to check and when to stop. `AGENTS.md` sets what an agent may do
  alone, and takes priority if the two ever seem to differ.

It joins up the ten [stage guides](00_overview.md), which hold the detail. Commands
and file formats are in the [reference](reference.md).

## The idea in brief

Causal inference asks how much a treatment changes an outcome. To answer it fairly,
the analysis must adjust for the right variables, and the data alone cannot say which
those are. A causal diagram (DAG) can: it records what is believed to cause what.

So the order is fixed:

1. **Data pre-processing** makes a cohort in which every variable has a clear meaning and time.
2. **Causal discovery** produces an agreed DAG, by testing the experts' diagram against the data.
3. **Causal inference** uses that DAG to choose the adjustment set, and only then estimates the effect.

| Phase | Stages | Question it answers | Product handed on | Used by |
|---|---|---|---|---|
| 1. Data pre-processing | 01-04 | What are we asking, and of whom? | Signed question; eligible cohorts; variable dictionary with roles and time tiers | Phases 2 and 3 |
| 2. Causal discovery | 05-06 | What causes what? | Expert DAG, plus a human decision on every proposed edit | Stage 07, which builds the **working DAG** |
| 3. Causal inference | 07-10 | How large is the effect, and how sure are we? | Adjustment set, estimates, sensitivity analyses, report | Readers and decision-makers |

Three rules follow:

- **No DAG, no effect estimate.** Never pick covariates because they predict the
  outcome, change the estimate or are statistically significant.
- **Discovery proposes; people decide.** A learned edge is a hypothesis. It enters the
  working DAG only when a named person accepts it at gate 06.
- **The result never chooses the DAG.** Settle the DAG, adjustment set and analysis plan
  before looking at any treatment effect. A later change is a logged deviation.

## Before discovery starts

Discovery cannot repair a badly defined question or cohort. Confirm that:

- [ ] Gates 01 to 04 are approved (`acer status`).
- [ ] Treatment, outcome, comparator, time zero and estimand are fixed.
- [ ] Every variable has a **role** and a **time tier** in `variables.yaml`.
- [ ] No covariate is measured after time zero.
- [ ] Derived duplicates are removed (for example, keep BMI or weight and height, not all three).
- [ ] You know which fields each site records, and which pairs no site records together.

If any fails, stop, say which one, and return to that stage.

## Part A. Causal discovery (stages 05 and 06)

### A1. Write the expert DAG before looking at associations

**Input:** the signed question, the literature summary and the variable dictionary.

1. Place the treatment and the outcome.
2. Add every common cause of the two, **including ones nobody measured** (`"latent": true`).
3. Add mediators, causes of treatment only, causes of outcome only, and links between confounders.
4. Give every arrow a rationale: a citation or a named person's judgement.
5. Look at what is missing. Each absent arrow claims "no direct effect", which is a
   stronger claim than drawing one. If unsure, draw it.

Use `templates/dag_elicitation.md` to work through it with clinicians and
`templates/expert_dag.json` for the file. An agent may draft the DAG; clinicians approve it.

**Check:** `acer dag validate expert_dag.json` reports `DAG OK` (no cycles, no arrow
backwards in time).

**Freeze the analysis plan here too** (`templates/analysis_plan.md`). It should already
say how discovery is allowed to change the DAG.

### A2. Choose the variables and background knowledge

- Include the treatment, the outcome and the baseline variables in the DAG.
- Leave out identifiers, derived duplicates, negative controls and, normally, mediators.
- Use time tiers in every run: a later variable cannot cause an earlier one.
- Use `forbidden_edges` and `required_edges` only for facts certain before seeing the
  data. Log each one. Never use them to obtain a preferred graph.

### A3. Choose the method

| Situation | Use | Why |
|---|---|---|
| Sites record different fields, or hidden confounding is plausible (the usual case) | `discovery.method: fci_overlap` (default) | FCI allows for unmeasured common causes; only aggregates leave a site |
| Every site records every variable **and** no hidden confounding can be defended | `discovery.method: pc` | Simpler, but wrong if a common cause is missing |
| A second opinion | `cross_checks: [ges, notears, lingam]` | Exploratory. Each rests on different assumptions and none allows for hidden confounding |
| What can this pattern of overlapping fields decide at all? | IOD (`acer.discovery.iod`) | A diagnostic, not a source for the working DAG |

The default test is based on linear correlation. It can miss curved relationships and is
approximate for yes/no variables, so state this as a limitation. Background:
[causal discovery methods](background/causal_discovery_methods.md).

### A4. Run it and check stability

Run `acer stage 06`. It searches once on the full data and again on repeated subsamples,
so each edge has a frequency. Report frequencies, never a single graph.

A high frequency means the search repeats itself on these data. It is **not** the
probability that the edge is causal: a bias shared by every subsample gives a stable, wrong edge.

### A5. Interpret each disagreement

Read `dag_comparison.csv`, `consensus_edges.csv`, `coverage.csv` and `ci_tests.csv` together.

| What you see | What it means | What to do |
|---|---|---|
| **agree** | An edge was found where the experts drew one | Keep it. Agreement supports the edge, but does not prove its direction |
| **data only** | A dependence the expert DAG does not explain | Consider a missing arrow, a missing common cause, selection or a coding problem, in that order. Look at `sepset_testable` and `mi_test_p` |
| **expert only** | The data did not show an expected edge | Weak evidence. Consider small samples, a curved relationship or low variation. Keep the arrow by default |
| **orientation conflict** | The data prefer the opposite direction | Check tiers and timing first. Reverse only with a clinical reason |
| **untestable** | No site records the pair together | The data are silent. Decide from knowledge, and list it as an assumption |
| **possible hidden cause** (`<->`) | Something unmeasured may cause both variables | Never treat it as a one-way arrow. Decide the `add_latent` edit; see below |
| Orientation `--` | The direction could not be determined | Decide the direction from timing and clinical knowledge |

**Hidden common causes need special care.** Every `<->` gets the verdict **possible hidden
cause** and an `add_latent` edit, even where the experts drew an arrow. The only exception is a
pair for which the expert DAG already has a latent common cause.

- **Accept** if an unmeasured cause of both is clinically plausible. Stage 07 adds a latent
  node pointing to both variables and keeps any arrow the experts drew.
- **Reject** if it is not. The mark can also appear by mistake when a weak association is
  missed: in the synthetic demo, two true arrows are marked `<->` in every subsample.
- If the experts drew nothing and a direct arrow is the better explanation, the person deciding
  can change `action` to `add` and check the direction.
- Between **treatment and outcome**, accepting means the effect cannot be identified by
  adjustment. The gate request reports `<->` here even when only some subsamples show it.
- A plain `->` does not rule out a hidden cause. The table merges `-->` (a cause) and `o->` (a
  cause, a hidden common cause, or both); the full marks are in `graph_combined.json`.

**Evidence differs in strength.** From strongest to weakest: a separation tested directly
at a site; a separation tested only on imputed data (`mi_test_p`), which assumes
relationships are the same at every site; an edge kept only because no site could test it,
which is **not evidence at all**.

### A6. Ask people to decide the edits

`proposed_edits.csv` has empty `decision`, `decided_by` and `reason` columns. For each row,
the agent gives the evidence, its strength, a clinical reading and **whether accepting it
changes the adjustment set**. A named person then fills in the three columns. The agent never does.

Judge an edit on evidence and plausibility, never on what it does to the treatment effect,
which nobody should have seen yet.

### A7. Hand over to causal inference

Discovery is finished when:

- [ ] Every proposed edit is marked accept or reject, with a name and a reason.
- [ ] Every possible hidden cause (`<->`) and every untestable pair has been discussed.
- [ ] A person has approved gate 06.

Stage 07 then builds `working_dag.json`: the expert DAG plus the accepted edits. **This is
the only graph causal inference may use**, not the raw discovery output.

## Part B. Causal inference (stages 07 to 10)

### B1. Turn the working DAG into an adjustment set

**Input:** `working_dag.json`. **Output:** `identification.json`.

| Role in the working DAG | Adjust? | Reason |
|---|---|---|
| Common cause of treatment and outcome (confounder) | Yes | Otherwise the groups are not comparable |
| Cause of the outcome only | Usually | Improves precision |
| Cause of the treatment only (instrument) | No | Adds noise and can amplify hidden bias |
| On the path from treatment to outcome (mediator) | No | Removes part of the effect being measured |
| Common effect of two variables (collider), or its consequence | Not by default | Can create a false association |
| Anything else caused by the treatment | No | Can introduce bias |

Do not choose variables one at a time from this table. Let the engine check the whole set
(`identification.adjustment: optimal`), and explain it in words: which paths it blocks, and
which it leaves open on purpose. Compare it with the set from the expert DAG alone; if they
differ, stage 09 reports both.

**Stop if the effect is not identified** (`valid_under_working_dag` is `false`, for example
because a latent variable causes both treatment and outcome). Do not estimate with an empty
or partial set. Offer the options in [stage 07](stages/3_inference/07_identification.md):
another design, such as an instrument or front-door adjustment; bounds; or reporting that
these data cannot answer the question.

### B2. Check that a comparison is possible

Every kind of patient in the analysis must have had some chance of each treatment
(positivity). Check overlap at every site before estimating. If it is poor, trimming or
overlap weighting can help, but **this changes who the answer applies to**. It needs a
person's decision and a new description of the estimand.

### B3. Estimate as planned

1. Run the primary estimator named in the analysis plan (default: cross-fitted AIPW).
2. Run at least two of the three preferred methods: target trial emulation with matching,
   the S-learner and the doubly robust causal forest. Stage 08 does not run these for you;
   see the [methods guide](background/methods_guide.md).
3. Give every method the same cohort, outcome and adjustment set, and state each estimand.
   An ATE and an ATT can differ without either being wrong.
4. Read the diagnostics (balance, overlap, calibration) **before** the effect.
5. Estimate per site first, then pool, and report how much the sites differ.

### B4. Explain disagreement between methods

Work through these in order: different estimands; different patients (matching and trimming
drop some); different adjustment variables; poor overlap; a badly fitting model. Report what
you find. Do not drop the method that disagrees.

### B5. Try to break the result

Stage 09 asks how wrong the assumptions must be to change the conclusion. Tie each check to
a weakness already identified:

| Weakness | Check |
|---|---|
| A confounder may be unmeasured | E-value; negative controls; sensemakr |
| A DAG edit was debatable | Re-estimate with the expert DAG's adjustment set |
| Fields were imputed from other sites | Imputation with and without site indicators; fraction of missing information |
| One site dominates | Leave one site out |
| The pipeline may create effects | Placebo treatment and random common cause refuters |

Passing these checks does not prove the DAG is right. They can expose problems, not rule them out.

### B6. Report the chain of reasoning

State, in this order: the result with its uncertainty; the estimand and population; the DAG
and how discovery changed it; the adjustment set and why; agreement between methods; which
assumptions could not be tested; what would overturn the conclusion.

## Using the same data twice

Learning the DAG and estimating the effect on the same patients makes the result look more
certain than it is. Choose one approach in the analysis plan:

- **Split the patients** (preferred when the sample allows). Run discovery on one part. Then
  start a new run on the other part, with the agreed DAG as its expert DAG.
- **Use all the data, and say so.** Label edges added by discovery as exploratory, and show
  the estimate with and without them.

The engine does not split the data for you.

## When to go back

Going back is normal. Doing it silently is not. Log the reason, rerun every later stage, and
ask for each gate to be signed again. ACER enforces this: later stages show as `out of date`.

| What you find | Return to |
|---|---|
| Treatment, outcome or time zero is unclear | 01 |
| Implausible distribution, unit or coding | 03 |
| Covariates measured after treatment, or selection on a common effect | 04 |
| A missing common cause, or a hidden confounder | 05 |
| A disputed edit that changes the adjustment set | 06 |
| Effect not identified | 05 if the DAG is incomplete; otherwise stop and report |
| No overlap | 04 (narrow the eligibility) or 07 (change the estimand), with approval |
| A failed negative control or refuter | 05, to look for a missing confounder; report it either way |

**The estimate being unexpected is never a reason to go back.**

## Agent procedure

An agent starting, or resuming, a study should:

1. Run `acer status --config <cfg>` and read `decision_log.md`. Do not rely on memory of an earlier session.
2. Find the first stage that is not approved. Work only on that stage.
3. Read its guide, and the matching part of this page.
4. Confirm the inputs exist and a person approved the previous gate. If `acer status` says
   `out of date`, restart from the stage it names.
5. Run the stage. Read every output, not only the gate request.
6. Compare the outputs with the gate criteria and the tables above.
7. Report in the format below, then stop and wait for the person.

```
Stage:            NN name
Input graph:      expert_dag.json | working_dag.json | not applicable
What was done:    ...
Result:           numbers, with uncertainty and the file each came from
Evidence:         tested directly | tested on imputed data | untestable | judgement
Assumptions:      which are new, and which could not be checked
Effect on the adjustment set:  none | changes from {...} to {...}
Decision needed:  the question, the options, my recommendation, who should decide
```

**Stop and ask a person when:** an input or sign-off is missing; the effect is not
identified; overlap is poor; an edit changes the adjustment set; `<->` appears between
treatment and outcome; a site would be excluded; the config changed after a sign-off; or you
are about to do something the analysis plan does not cover.

## Common mistakes

| Mistake | Instead |
|---|---|
| Estimating first and drawing the DAG afterwards | DAG and plan first |
| Treating the discovered graph as the truth | Compare it with the expert DAG, then ask for decisions |
| Adjusting for every available variable | Use the set derived from the working DAG |
| Reading a missing edge as proof of no effect | Say the data did not show one |
| Reading a coefficient of a confounder as its causal effect | Interpret only the treatment effect |
| Using SHAP or feature importance to choose confounders | These describe prediction, not causes |
| Saying "the methods agree, so it is causal" | They share the same DAG, so share its errors |

## Following this without the `acer` command

The structure does not depend on the software. Keep the same order, the same products (expert
DAG, edit decisions, working DAG, adjustment set, analysis plan, decision log) and the same
human decisions, and use any tools you like. R and Python options are in the
[methods guide](background/methods_guide.md).
