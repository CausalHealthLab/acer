# DAG elicitation worksheet

Participants: | Date: | Facilitator:

Work outward from treatment (A) and outcome (Y). For every arrow, record why.

## 1. Treatment and outcome
- A = 
- Y = 
- Does A cause Y in principle (mechanism)? 

## 2. Common causes of A and Y (confounders)
| Variable | Measured? | → A because | → Y because | Citation / judgement |
|---|---|---|---|---|

## 3. Causes of A only (possible instruments / precision loss)
| Variable | Why it affects A | Could it affect Y other than via A? |
|---|---|---|

## 4. Causes of Y only (precision variables)
| Variable | Why |
|---|---|

## 5. Mediators (A → M → Y): never adjust for these for the total effect
| Variable | Why |
|---|---|

## 6. Relations among confounders
List arrows between the variables in section 2 (e.g. age → CKD).

## 7. Selection and measurement
- Is cohort entry influenced by A, Y or their causes? (selection node S)
- Is any variable measured differently by treatment group?

## 8. Unmeasured variables
| Latent variable | Affects | Proxy available? |
|---|---|---|

## 9. Temporal tiers
| Tier | Variables |
|---|---|
| 0 fixed | |
| 1 baseline | |
| 2 treatment | |
| 3 post-treatment | |
| 4 outcome | |

Encode the result in `expert_dag.json` (start from `templates/expert_dag.json`), then run `acer dag validate expert_dag.json`.
