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
