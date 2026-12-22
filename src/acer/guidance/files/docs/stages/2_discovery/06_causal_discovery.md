# Stage 06: Causal discovery

## Purpose
Use the data to test and challenge the expert DAG: find edges the experts
missed, flag edges the data contradict, and check which structures hold across
sites. Discovery **informs** the DAG; it does not replace it.

## Inputs
- Cohort data per site (gate 04).
- `expert_dag.json` and temporal tiers (gate 05).

## Steps
Sites usually record different fields. The default method (`discovery.method:
fci_overlap`) is federated: only aggregates leave a site. See
`docs/background/overlapping_sites_design.md`.

1. **Share aggregates**: each site shares its sample size and the correlation
   matrix of the discovery variables it records (`site_summaries.json`).
   `coverage.csv` counts, for every pair of variables, the sites that record
   both. Pairs recorded together at no site are **untestable**.
2. **Per-site FCI** (causal-learn) on each site's own variables, with tier
   background knowledge. FCI rather than PC, because a site that lacks
   variables has latent confounding by construction. Output: one PAG per site.
3. **Combined FCI** over the union of variables, using the overlap Fisher-z
   test: each test X ⫫ Y | S combines the sites that recorded X, Y and S. A
   test no site can run returns "not shown independent", so an edge is never
   removed for lack of data.
4. **Stability**: rerun the combined FCI on federated subsamples (each site
   shares the correlation matrix of a random subsample); report edge and
   orientation frequencies (`edge_stability.csv`, `consensus_edges.csv`).
5. **Compare with the expert DAG**: agree, data only, expert only, orientation
   conflict, possible hidden cause (`<->`), untestable. For a data-only edge, find the set the expert DAG says
   separates the pair. If some site records it, the federated test decides. If
   none does, the separation is also tested on the multiply imputed stacked
   data (`mi_test_p`). That evidence is model-based and rests on the
   assumption that relationships transport across sites, so say so.
6. **Implied independencies** of the expert DAG are tested wherever some site
   records the variables involved (`ci_tests.csv`, Holm-corrected).
7. **Exploratory cross-checks** (`discovery.cross_checks`) on one imputed
   dataset: causal-learn GES, gcastle NOTEARS, lingam DirectLiNGAM.
8. **Propose edits** in `proposed_edits.csv`. Humans decide.

`discovery.method: pc` keeps ACER's original per-site PC with bootstrap
consensus, which is valid only when every site records every discovery variable.

## Outputs
- `site_summaries.json`, `coverage.csv`, `graphs/<site>.json`, `graph_combined.json`, `graph_consensus.json`, `cross_checks.csv`
- `edge_stability.csv`, `consensus_edges.csv`
- `dag_comparison.csv`, `dag_comparison.md`, `ci_tests.csv`, `proposed_edits.csv`
- After the gate, stage 07 builds `working_dag.json` (expert DAG plus the
  accepted edits) from the `decision` column of `proposed_edits.csv`

## Gate 06 (human: clinical lead)
- [ ] Each proposed edit has an accept/reject decision with reason.
- [ ] Accepted edits keep the DAG acyclic and respect tiers (checked again in stage 07).

## Agent notes
- Interpret each result with the table in `docs/causal_workflow.md` (A5).
- Never fill in `decision`, `decided_by` or `reason` in `proposed_edits.csv`. A
  person does. Give them the evidence and the effect on the adjustment set.
- Rerunning this stage replaces `proposed_edits.csv` and any decisions in it. Ask
  the person to keep a copy first, and to decide again on the new file.
- Present every `add_latent` edit as a question, not a finding: `<->` suggests an
  unmeasured common cause, but missed weak associations can produce it too. Say
  what the hidden cause might be, and whether accepting it leaves the effect identified.
- Report edge frequencies, not just a single graph.
- An edge found at one site only is a hypothesis about that site
  (coding, population, or practice differences), not a general finding.
- If the data contradict a key expert assumption that affects the adjustment
  set, flag it as **high priority** in the gate request.

## Pitfalls
- Faithfulness violations and small samples make PC unstable: rely on bootstrap.
- Deterministic relations (BMI from weight and height) break CI tests; drop
  derived variables.
- Selection bias from cohort eligibility can induce spurious edges.
- Learning structure and estimating effects on the same data overstates
  certainty; consider sample-splitting.
