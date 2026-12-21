# Causal discovery methods

*Last updated 21 December 2026.*

Causal discovery tries to learn the causal structure among variables (who causes whom) from data, usually combined with what experts already know. Its output is a causal graph, which then tells a causal inference analysis which variables are confounders to adjust for and which are mediators or colliders to leave alone. This page explains the main families of methods, what they assume, what they can and cannot tell you, and how they relate to the expert-drawn DAGs used in the [samuel-3](https://github.com/samuel-book/samuel-3) stroke project. The companion page, [Causal inference methods for estimating treatment effects](causal_inference_methods.md), covers estimating treatment effects once the structure is agreed.

## What causal discovery is

A **directed acyclic graph (DAG)** draws each variable as a node and each direct causal effect as an arrow; "acyclic" means you can never follow arrows back to where you started. Causal inference usually takes the DAG as given, drawn from clinical knowledge. Causal discovery asks the reverse question: given data on the variables, which DAGs are consistent with it?

The key insight is that different causal structures leave different fingerprints of statistical dependence and independence. Every DAG is built from three junctions:

```mermaid
flowchart LR
  subgraph chain["Chain (mediator): A and C dependent; independent given B"]
    direction LR
    A1((A)) --> B1((B)) --> C1((C))
  end
  subgraph fork["Fork (confounder): A and C dependent; independent given B"]
    direction TB
    B2((B)) --> A2((A))
    B2 --> C2((C))
  end
  subgraph collider["Collider (v-structure): A and C independent; dependent given B"]
    direction TB
    A3((A)) --> B3((B))
    C3((C)) --> B3
  end
  chain ~~~ fork ~~~ collider
  style collider stroke:#1f77b4,stroke-width:2px
```

A chain and a fork produce the same pattern: A and C are associated, but the association disappears once you condition on B. Data alone therefore cannot tell them apart. A collider is different: A and C are independent, but become associated once you condition on B. This asymmetry is what lets discovery algorithms orient some arrows. It is also why adjusting for a collider (for example, analysing only patients who survived to discharge) can create bias.

Because chains and forks look alike, data usually identify only a **Markov equivalence class**: a set of DAGs sharing the same skeleton (which variables are joined) and the same colliders. It is drawn as a partially directed graph (a CPDAG), with undirected edges where the data cannot decide the direction.

## Assumptions behind causal discovery

Every discovery method links the graph to the data through assumptions. They are strong, and in routine clinical data at least one is usually doubtful, so the output is best read as a set of hypotheses rather than a finding.

| Assumption | Plain meaning | What goes wrong if it fails |
| --- | --- | --- |
| Causal Markov condition | Each variable is independent of its non-effects, given its direct causes | Independence tests no longer reflect the graph |
| Faithfulness | Every independence in the data comes from the graph, not from effects that happen to cancel out | A real arrow can be removed because two paths offset each other |
| Causal sufficiency | No unmeasured common cause of two measured variables | Spurious arrows between variables that share a hidden cause; use FCI instead of PC |
| Acyclicity | No feedback loops | Cyclic processes (for example blood pressure and kidney function over time) are misrepresented |
| Correct test or score | The statistical test or score suits the data types and relationships | Non-linear or mixed data types analysed with linear-Gaussian tests give wrong edges |
| Independent, identically distributed samples | Patients come from one stable population | Pooling sites or years with different practice can create or hide edges |
| No selection bias | The dataset is not selected on a variable in the graph | Selecting on a collider (for example, only admitted patients) creates spurious dependence |

Two further practical issues matter in clinical data. **Sample size:** independence tests lose power with many conditioning variables, so weak edges are missed. **Measurement and timing:** variables recorded after treatment, or with error, can distort the structure. Ordering variables in time (tiers) is one of the most useful pieces of background knowledge, because a later variable cannot cause an earlier one.

## Constraint-based methods: PC and FCI

Constraint-based methods run many conditional independence tests and keep only the graphs consistent with the results. They are the most widely used family and the easiest to explain, because every edge that is removed can be traced to a specific test.

### The PC algorithm

The PC algorithm (named after its authors, Peter Spirtes and Clark Glymour) assumes causal sufficiency, so no hidden common causes.

```mermaid
flowchart LR
  subgraph s1["1. Start fully joined"]
    direction TB
    a1((A)) --- b1((B))
    a1 --- c1((C))
    b1 --- c1
    a1 --- d1((D))
    b1 --- d1
    c1 --- d1
  end
  subgraph s2["2. Remove edges: A ⊥ B; A ⊥ D | C; B ⊥ D | C"]
    direction TB
    a2((A)) --- c2((C))
    b2((B)) --- c2
    c2 --- d2((D))
  end
  subgraph s3["3. Orient colliders: A → C ← B"]
    direction TB
    a3((A)) --> c3((C))
    b3((B)) --> c3
    c3 --- d3((D))
  end
  subgraph s4["4. Propagate: C → D"]
    direction TB
    a4((A)) --> c4((C))
    b4((B)) --> c4
    c4 --> d4((D))
  end
  s1 ~~~ s2 ~~~ s3 ~~~ s4
```

1. **Start** with every pair of variables joined by an undirected edge.
2. **Remove edges.** For each pair, test whether they are independent, first unconditionally, then given one other neighbouring variable, then two, and so on. Remove the edge as soon as any conditioning set makes them independent, and record that set.
3. **Orient colliders.** For every pattern A — C — B where A and B are not joined, orient A → C ← B if C was not in the set that separated A and B.
4. **Propagate.** Orient further edges where the alternative would create a new collider or a cycle (Meek's rules).

The result is a CPDAG: some edges directed, others left undirected because the data cannot decide them. The choice of independence test matters: partial correlation (Fisher's z) for continuous, roughly linear data; chi-squared or G-squared for categorical data; and kernel or mixed-data tests for non-linear or mixed variables.

### FCI: allowing for hidden confounders

Fast Causal Inference (FCI) drops the assumption of causal sufficiency. It outputs a partial ancestral graph (PAG) with richer edge marks: A → B means A causes B; A ↔ B means a hidden common cause; and a circle mark (A o→ B) means the data cannot tell. For observational clinical data, where unrecorded severity or frailty is likely, FCI is the more honest choice, at the cost of a less specific answer.

### Strengths and weaknesses

- **Strengths:** transparent, test by test; scales to moderate numbers of variables; FCI allows for latent confounding.
- **Weaknesses:** errors in early tests cascade into later steps; the result depends on the significance level; weak effects are missed in small samples; order-dependence in the original algorithm (fixed in the "stable" PC variant).

## Score-based methods: GES and NOTEARS

Score-based methods treat discovery as a search: each candidate graph is given a score for how well it fits the data, penalised for complexity, and the search looks for the best-scoring graph. A common score is the Bayesian information criterion (BIC), which rewards fit and penalises every extra edge.

**Greedy Equivalence Search (GES)** searches over equivalence classes rather than single DAGs. A forward phase adds the single edge that most improves the score, until no addition helps; a backward phase then removes edges while that improves the score. With a consistent score and enough data, GES finds the true equivalence class, and it is often more stable than PC because it does not rely on a cascade of individual tests.

**NOTEARS** recasts the search as continuous optimisation. It fits a weighted adjacency matrix (one number per possible arrow) and adds a smooth penalty that is zero only when the graph has no cycles, so standard gradient methods can be used. Variants extend it to non-linear relationships with neural networks. It is fast and convenient, but its results can depend on the scale of the variables, so standardising the data can change the graph it returns.

### Strengths and weaknesses

- **Strengths:** a single global score to compare graphs; less sensitive to individual test errors; easy to add penalties or prior knowledge.
- **Weaknesses:** the search space grows very fast with the number of variables; usually assumes no hidden confounders; the score must suit the data (linear-Gaussian BIC for continuous data, BDeu or similar for categorical data).
- **Hybrid methods** combine both ideas: for example, use independence tests to restrict the candidate edges, then a score-based search within them.

## Functional and asymmetry methods: LiNGAM and ANM

Constraint- and score-based methods usually stop at an equivalence class, leaving some arrows undirected. Functional methods go further by making assumptions about *how* each variable depends on its causes. Under those assumptions, cause and effect leave different traces even for just two variables.

**LiNGAM** (linear non-Gaussian acyclic model) assumes each variable is a linear function of its causes plus independent noise that is *not* normally distributed. In the true causal direction, the leftover noise is independent of the cause; fitted the wrong way round, it is not. This lets LiNGAM recover a full causal ordering, and so a fully directed DAG. DirectLiNGAM finds the ordering one variable at a time.

**Additive noise models (ANM)** relax linearity: each variable is any (possibly non-linear) function of its causes plus independent noise. Fitting a flexible regression in both directions and testing whether the residuals are independent of the input shows which direction fits the model. Related methods include post-non-linear models and information-geometric approaches.

### Strengths and weaknesses

- **Strengths:** can orient edges that PC and GES leave undirected, including between just two variables.
- **Weaknesses:** rely on assumptions about noise and functional form that are hard to check; linear-Gaussian data, or measurement error, can make them fail; little support for discrete variables such as categories or scores, which are common in clinical audit data.

## Comparing the method families

| Family | Examples | Output | Allows hidden confounders? | Best suited to |
| --- | --- | --- | --- | --- |
| Constraint-based | PC, FCI | Equivalence class (CPDAG) or PAG | FCI only | Transparent, test-by-test reasoning; moderate numbers of variables |
| Score-based | GES, NOTEARS | Equivalence class or single DAG | No (standard versions) | Stable search when the scoring model suits the data |
| Functional | LiNGAM, ANM | Fully directed DAG | Some extensions | Continuous data with non-Gaussian noise or non-linear effects |
| Time-series | Granger causality, PCMCI | Lagged causal graph | Limited | Repeated measurements over time |

Software: [causal-learn](https://github.com/py-why/causal-learn) (Python; PC, FCI, GES, LiNGAM and more), [gCastle](https://github.com/huawei-noah/trustworthyAI/tree/master/gcastle) (Python; NOTEARS and variants), [lingam](https://github.com/cdt15/lingam) (Python), and pcalg and bnlearn in R. [DoWhy](https://github.com/py-why/dowhy) can check a DAG's testable implications against data and then use it for effect estimation.

## From discovery to inference: background knowledge and samuel-3

In clinical work, causal discovery is rarely used alone. Its most useful role is to sit beside an expert-drawn DAG: to suggest arrows the experts did not draw, flag arrows the data do not support, and test the DAG's implications before it is used to choose confounders.

### Adding background knowledge

Most software lets you constrain the search with what is already known. This shrinks the search space, avoids implausible arrows, and usually improves accuracy more than a cleverer algorithm.

- **Tiers (temporal order):** for example, age and pre-stroke characteristics first; stroke severity and arrival times next; treatments next; outcome last. No arrow may point backwards in time.
- **Required edges:** arrows that are clinically certain, such as thrombolysis to outcome.
- **Forbidden edges:** arrows that are impossible, such as outcome to age.

### The samuel-3 DAGs

samuel-3 uses expert-drawn DAGs ([9_DAGs](https://github.com/samuel-book/samuel-3/tree/main/9_DAGs)) to decide which variables to adjust for, rather than learning the structure from data. The DAG for non-mild stroke with early arrival is below. Treatments and outcome are in red; solid arrows are assumed effects and dashed arrows weaker or less certain ones. A variable with arrows into both a treatment and the outcome is a confounder.

```mermaid
flowchart TB
  age((Age))
  af((Atrial<br/>fibrillation))
  chf((Congestive<br/>heart failure))
  anticoag((Anticoagulation<br/>use))
  nihss((Stroke<br/>severity))
  diabetes((Diabetes))
  team((Stroke<br/>team))
  hyp((Hypertension))
  mrs((Prior<br/>disability))
  ivt((Thrombolysis<br/>use/time))
  mt((Thrombectomy<br/>use/time))
  outcome((Outcome))

  age --> af & chf & nihss & diabetes & hyp & mrs & outcome
  age -.-> ivt & mt
  af --> anticoag
  af -.-> outcome
  chf -.-> ivt & outcome
  anticoag --> ivt
  nihss --> ivt & mt & outcome
  diabetes -.-> ivt & mt & outcome
  team --> ivt & mt & outcome
  hyp -.-> ivt & mt & outcome
  mrs --> ivt & mt & outcome
  ivt --> mt
  ivt --> outcome
  mt --> outcome

  classDef key stroke:#d62728,stroke-width:3px,color:#d62728
  class ivt,mt,outcome key
```

*Expert-drawn DAG for thrombolysis, thrombectomy and outcome in non-mild stroke with early arrival, from the samuel-3 `9_DAGs` notebook. Red: treatments and outcome. Solid arrows: assumed effects; dashed: weaker or less certain.*

In this DAG, stroke severity, prior disability, stroke team, age, diabetes and hypertension have arrows into both thrombectomy and outcome, so they are confounders for thrombectomy. Thrombolysis is both a treatment and a cause of thrombectomy use. These are exactly the variables matched on in the target trial emulation and used as features in the S-learner and causal forest (see [Causal inference methods for estimating treatment effects](causal_inference_methods.md)). Onset time and arrival-to-scan time, which also affect treatment, are not included in the DAG.

### Ways discovery could support this work

1. **Check the expert DAG against data.** Test its implied conditional independences (for example with DoWhy or dagitty). A failed test points to a missing arrow or a missing confounder.
2. **Run PC or FCI with tiers** on the same variables and compare the learned graph with the expert one; discuss every disagreement with clinicians rather than accepting either automatically.
3. **Prefer FCI** for audit data, because unrecorded factors (frailty, imaging findings, patient wishes) are likely to confound treatment and outcome.
4. **Probe stability** by re-running on bootstrap samples, different years or groups of stroke teams, and reporting how often each edge appears.
5. **Feed the result back** into the choice of confounders, then into the sensitivity analyses (for example, adding a variable the learned graph links to both treatment and outcome).

The samuel-3 feature-selection notebooks ([2_feature_selection](https://github.com/samuel-book/samuel-3/tree/main/2_feature_selection)) answer a related but different question: which variables best *predict* treatment use or outcome. A strong predictor is not necessarily a cause, and a mediator can predict outcome well but must not be adjusted for, so predictive selection is a useful input to discussion, not a substitute for a causal graph.

## Practical guidance and limitations

- **Treat output as hypotheses.** A learned graph is a set of suggestions consistent with the data under strong assumptions, not proof of causation.
- **Start from the question and a draft DAG.** Use discovery to challenge and refine it, not to replace clinical reasoning.
- **Choose the method to fit the data.** Mixed continuous and categorical audit data need tests or scores that handle mixed types; check that the noise and linearity assumptions are plausible before using LiNGAM or NOTEARS.
- **Use time order.** Tiers are the cheapest and most powerful background knowledge available.
- **Report stability.** Give edge frequencies across bootstrap samples and settings (significance level, score, algorithm), not a single graph.
- **Beware selection.** Analysing only patients who survived, were admitted, or had a test recorded can create spurious edges by conditioning on a collider.
- **Keep variables pre-treatment where intended.** Including variables measured after treatment mixes mediators with confounders.

## Sources and further reading

- Spirtes P, Glymour C, Scheines R. *Causation, Prediction, and Search*. 2nd ed. MIT Press, 2000. (PC and FCI)
- Pearl J. *Causality: Models, Reasoning, and Inference*. 2nd ed. Cambridge University Press, 2009.
- Chickering DM. Optimal structure identification with greedy search. *J Mach Learn Res* 2002;3:507–554. (GES)
- Zheng X, Aragam B, Ravikumar P, Xing EP. DAGs with NO TEARS: continuous optimization for structure learning. *NeurIPS* 2018.
- Shimizu S, Hoyer PO, Hyvärinen A, Kerminen A. A linear non-Gaussian acyclic model for causal discovery. *J Mach Learn Res* 2006;7:2003–2030.
- Hoyer PO et al. Nonlinear causal discovery with additive noise models. *NeurIPS* 2008.
- Glymour C, Zhang K, Spirtes P. Review of causal discovery methods based on graphical models. *Front Genet* 2019;10:524.
- Tennant PWG et al. Use of directed acyclic graphs (DAGs) to identify confounders in applied health research. *Int J Epidemiol* 2021;50:620–632.
- [samuel-book/samuel-3](https://github.com/samuel-book/samuel-3), notebook [9_DAGs/01_thrombolysis_thrombectomy_dag.ipynb](https://github.com/samuel-book/samuel-3/blob/main/9_DAGs/01_thrombolysis_thrombectomy_dag.ipynb)
