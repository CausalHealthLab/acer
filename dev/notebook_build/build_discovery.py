"""Stage 06 causal discovery, split into 06a (federated FCI) and 06c (comparison with the expert DAG and
proposed edits). 06b (IOD) is built by build_notebooks.py. Imported by build_notebooks.py.

The cells are taken from the single-notebook version (build_notebooks.nb06) so that code and commentary are
not duplicated; only the headers, the stage-run cell of 06c and the conclusions are new."""
import build_notebooks as BN
import methods_text
import plain_language
from build_notebooks import B, header, setup_cells

OLD = "06_causal_discovery"
_old = methods_text.M[OLD]
methods_text.M["06a_federated_fci"] = [m for m in _old if not m[0].startswith(("Test of the expert", "Holm", "Exploratory"))]
methods_text.M["06c_expert_comparison"] = [m for m in _old if m[0].startswith(("Test of the expert", "Holm", "Exploratory"))]

FIT06 = ("Stage 06 is split into three notebooks: 06a learns the causal links from the four hospitals' data, 06b "
         "(optional, more technical) asks which links the hospitals' data could decide at all, and 06c compares the "
         "learned links with the experts' diagram and records the changes a clinician accepts.")
_s = plain_language.SPEC[OLD]
plain_language.SPEC["06a_federated_fci"] = dict(
    fit="This notebook is stage 06a, in phase 2 (causal discovery). Stage 05 recorded the clinical team's beliefs "
        "about cause and effect as a diagram, and those beliefs could be wrong. Causal discovery uses the data to find "
        "which variables are directly linked and, where possible, in which direction. " + FIT06,
    terms=_s["terms"],
    aims=[_s["aims"][0], _s["aims"][1],
          "Because the data are simulated, check the learned links against the true links."])
plain_language.SPEC["06c_expert_comparison"] = dict(
    fit="This notebook is stage 06c, the end of phase 2 (causal discovery). " + FIT06 + " The diagram agreed here "
        "(the working DAG) is what phase 3 (causal inference) uses to decide what to adjust for.",
    terms=["dag", "disc", "ci_test", "hidden", "untest", "imp"],
    aims=["Compare the links learned from the data with the experts' diagram from stage 05.",
          "Test what the experts' diagram predicts about the data, where any hospital (or the imputed data) can test it.",
          "Propose changes for a clinician to accept or reject, check the result against other discovery methods, and draw the working diagram."])


def _captured_nb06():
    """Build the single-notebook version in memory and return its cells."""
    cells = []

    class Capture(BN.B):
        def save(self):
            cells.extend(self.cells)

    original = BN.B
    BN.B = Capture
    try:
        BN.nb06()
    finally:
        BN.B = original
    return cells


def _section(cells, start, stop=None):
    """Cells from the markdown cell starting with 'start' up to (not including) the one starting with 'stop'."""
    i = next(k for k, c in enumerate(cells) if c.cell_type == "markdown" and c.source.startswith(start))
    j = len(cells) if stop is None else next(k for k, c in enumerate(cells) if k > i and c.cell_type == "markdown" and c.source.startswith(stop))
    return cells[i:j]


def nb06a():
    cells = _captured_nb06()
    b = B("06a_federated_fci")
    b.md(header(
        "Stage 06a: learning causal links from four sites that record different fields (federated FCI)",
        "Causal discovery asks which links between variables the data support. Here no site records every "
        "variable, so ACER runs a *federated* discovery: each site shares only a correlation matrix, and causal-learn's "
        "FCI algorithm runs over the union of all variables with an independence test that, for each question, uses "
        "the sites that recorded the variables involved. Pairs recorded together nowhere cannot be tested and are "
        "flagged. The stability of each link is checked on federated subsamples, and, because the data are "
        "synthetic, the result is scored against the true graph.",
        ["Show what each site shares and which pairs no site can test.",
         "Run FCI per site and combined, with federated subsampling for stability.", "Score against the truth."],
        ["`runs/notebooks/nb06a/04_cohort/cohort/*.csv`", "`examples/synthetic_multisite/true_dag.json` (evaluation only)"],
        ["`runs/notebooks/nb06a/06_causal_discovery/`", "`notebooks/outputs/nb06_coverage.png`",
         "`notebooks/outputs/nb06_edge_stability.png`"]))
    setup_cells(b, "nb06a", "06")
    body = _section(cells, "## What each site shares", "## Comparison with the expert DAG")
    body[[k for k, c in enumerate(body) if c.source.startswith("## Stage 06: stability")][0]].source = body[
        [k for k, c in enumerate(body) if c.source.startswith("## Stage 06: stability")][0]].source.replace(
        "## Stage 06: stability, comparison and proposals", "## Stability across federated subsamples")
    b.cells += body + _section(cells, "## Scoring against the truth", "The expert DAG with the accepted addition")
    b.md("## Conclusions")
    b.comm("conclusion")
    b.save()


def nb06c():
    cells = _captured_nb06()
    b = B("06c_expert_comparison")
    b.md(header(
        "Stage 06c: comparing the learned links with the expert DAG, and agreeing the working DAG",
        "This notebook runs stage 06 (federated FCI, as in 06a) and compares the links it keeps with the experts' "
        "diagram from stage 05. It tests the independencies the experts' diagram implies, wherever some site records "
        "the variables involved, proposes edits for a clinician to accept or reject, cross-checks the learned links "
        "with three other discovery methods, and draws the working DAG that phase 3 uses.",
        ["Compare with the expert DAG.", "Test the expert DAG's implications.", "Propose edits, cross-check and draw the working DAG."],
        ["`runs/notebooks/nb06c/04_cohort/cohort/*.csv`", "`runs/notebooks/nb06c/04_cohort/imputed/imputed.csv.gz`",
         "`runs/notebooks/nb06c/05_expert_dag/expert_dag.json`"],
        ["`runs/notebooks/nb06c/06_causal_discovery/` (`dag_comparison.csv`, `ci_tests.csv`, `proposed_edits.csv`, "
         "`cross_checks.csv`)", "`notebooks/outputs/nb06_working_dag.png`"]))
    setup_cells(b, "nb06c", "06")
    b.md("## Run stage 06\n\nStage 06 learns the links with federated FCI (notebook 06a shows each step), keeps those "
         "found in at least 60% of 20 federated subsamples, compares them with the expert DAG, tests the expert DAG's "
         "implied independencies and runs the cross-checks.")
    b.code('from acer.pipeline import run_stage\n\nrun_stage(ctx, "06")\nd6 = ctx.stage_dir("06")\n'
           'cons = pd.read_csv(d6 / "consensus_edges.csv")\n'
           'print(int(cons.consensus.sum()), "links kept out of", len(cons), "pairs ever linked")')
    b.comm("run")
    b.cells += (_section(cells, "## Comparison with the expert DAG", "## Scoring against the truth")
                + _section(cells, "The expert DAG with the accepted addition", "## Conclusions"))
    b.md("## Conclusions")
    b.comm("conclusion")
    b.save()
