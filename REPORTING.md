# How to read this analysis

**Draft 0.2.0 · Synthetic example only.** A reviewer gets a draft with the wrong price and day. She sends it back and names the price. Another reviewer fixes the price but approves the wrong day. Their review scores coincide. Their approval decisions have different consequences.

## Four questions, four possible decisions

The table uses **invented inputs** to test the analysis. It cannot answer the questions about professionals. The estimate is marks minus checklist in the second session, adjusted for baseline and draft set. Negative differences favour marks on all four outcomes.

| Question | Adjusted difference in this fixture | 95% interval | How to interpret an interval like this |
|---|---:|---:|---|
| Q1. Missed and introduced errors per assigned draft | −0.068 | −0.224 to +0.089 | Both improvement and harm remain possible. |
| Q2. Miss rate for the six errors the tool skips | +25.9 percentage points | +14.3 to +37.4 | A warning about unmarked errors. This secondary endpoint cannot establish the primary claim. |
| Q3. Returns of clean drafts | −4.2 percentage points | −15.4 to +7.1 | Estimate only. Each person sees just two clean drafts in this block. |
| Q4. Active time per draft | +28.4 seconds | −10.5 to +67.3 | The interval includes zero and exceeds the illustrative 30-second ceiling. Neither speed nor acceptability is established. |

The invented records intentionally make unmarked errors harder to catch. No one should use these numbers to choose a commercial tool. See the [complete output](results/synthetic_example_output.json) and the [operating characteristics](results/POWER.md). In scenario B, with more misses on unmarked text, a study of 72 has only a 36% simulated chance of detecting a reduction on Q1, compared with 81% in scenario A. The 72-person plan is provisional.

## Approval measures

The analysis also reports the share approved, the share approved with any error and the number of approved errors, **each divided by all assigned block 2 drafts of included reviewers**. These descriptive measures travel together. A reviewer who returns all eight drafts has no approved errors and delivers nothing. They must not be used to replace Q1 after seeing data. [Reproduce the exact counterexample.](audit/)

The original planning simulation draws new errors directly and does not jointly model decisions and errors. The example CSV generator separately sets new errors on returns to zero. Consequently, the power table is an approximation for the review score, and does not provide power for approval measures. Before registration simulate correlated returns, misses and edits using plausible ranges informed by blinded pilot checks. Reassess sensitivity to only 16 draft clusters and to the error density. Recompute the target before recruitment into the main study.

## Who started and who finished?

Prepopulate the assigned rows for both blocks. Record a start once a reviewer opens the first scored draft of block 2. A finish means all eight scored submissions, following a complete baseline. Reconcile assigned, baseline-complete, started and finished counts by arm **outside the scored tables**. Treat incomplete baseline as ineligible to start block 2. Investigate discrepancies or repeat starts before using the counts. Describe non-return before block 2 separately, even if attrition after starting is low.

For custom inputs provide two files and a prechosen time margin. The two optional start counts come from a separate session log. The following is a software check on the supplied fictional files. It invents 36 and 45 starters with 36 completions each.

```sh
python scripts/analyze.py --reviews data/synthetic_reviews.csv --errors data/synthetic_errors.csv --time-margin-seconds 30 --started-control 36 --started-flags 45
```

The check marks Q1 exploratory because 9 of 81 starters did not finish. With exactly 10% missing it leaves the original study rule intact. Missing counts withhold the CLI's primary conclusion. The core estimator cannot infer starts and retains its manual reminder. The tool cannot verify a session log, preregistration or eligibility. The 10% threshold does not guarantee unbiased results. Report differential attrition and examine how conclusions change under plausible missing scores. Q1 has no natural upper bound on introduced errors, so a finite worst case requires an explicit assumption. Do not equate missing data with zero errors.

## Decisions for a replication

- Freeze the exact material, mask and scoring versions, record disagreements before adjudication, and publish the item and reviewer flow. Keep scoring blind to arm. Require separate judgements of whether an error was caught and whether a still-incorrect text was approved.
- Report Q2 alongside Q1 even when it runs against the expected direction. Two clean drafts with false alarms cannot isolate the effect of a false alarm from the rest of the interface. An experiment varying the presence of marks on clean text would answer that question.
- A screen mark can change incentives, attention or trust. The protocol measures decisions, not gaze or intent. A later test could randomise immediate versus delayed marks after a first pass with equal time caps. That is a different experiment.
- For a business decision, determine acceptable risks and review costs before seeing results. A reduction in Q1 alone does not justify a rollout. Keep release under human control and compare the approved artifact with the delivered one.
