# Stage 10: Reporting and reproducibility

## Purpose
Report the result, its uncertainty and its assumptions so a reader can judge it
and another team can reproduce it.

## Inputs
- All previous artefacts and sign-offs.

## Steps
1. **Generate the report** (`acer stage 10`): question and estimand, data
   sources, cohort flow, DAG and how discovery changed it, identification,
   per-site and pooled estimates, sensitivity analyses, limitations,
   decision log, sign-off table.
2. **Follow reporting guidelines**: STROBE and RECORD (routinely collected
   data), RECORD-PE (pharmacoepidemiology), TARGET (target trial emulation,
   2025). Fill the checklist in the report appendix.
3. **Results package**: config, code version (git commit), environment lock
   (`requirements.lock`, `renv.lock`), manifests, aggregate outputs only.
4. **Output checking**: apply the site's disclosure rules before anything
   leaves the trusted environment.

## Outputs
- `report.md` (and rendered HTML/PDF)
- `results_package.zip`

## Gate 10 (human: PI)
- [ ] Every number in the report traces to a manifest.
- [ ] Limitations include each untested assumption.
- [ ] Disclosure check passed.

## Agent notes
- Report in this order: result and uncertainty; estimand and population; the DAG
  and how discovery changed it; adjustment set; agreement between methods; what
  could not be tested; what would overturn the conclusion.
- The engine leaves the limitations for you to complete. Draft them from the actual run:
  name the untestable pairs, `<->` edges, imputed fields and failed checks.
- Give the ACER version (`acer.__version__`); the manifest records only the git
  commit of the folder the study was run from.
- The results package leaves out the patient-level folders the engine creates. Check
  it for anything saved elsewhere before a person releases it.

## Pitfalls
- Describing discovered edges as established causes.
- Reporting only the pooled estimate when sites differ.
- Leaving out analyses that were run but disagreed.
