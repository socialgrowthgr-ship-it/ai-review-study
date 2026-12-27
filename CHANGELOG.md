# Changelog

## 0.2.0 (27 December 2026)

- Clarify the original review score. Keep Q1 and all four estimators unchanged. Separate errors in approved work from misses on returns with an exact synthetic audit.
- Add descriptive approval measures and check pooled block 2 attrition using operator-supplied counts. Require a time margin for custom inputs. Excluded reviewer counts replace codes in the CLI.
- Add selective related work, four worked interpretations and a separate creative allocation planning simulation. No human data or evidence of product impact.

## 0.1.1 (27 December 2026)

Correction to the simulated review times, found in an audit by ChatGPT. The simulations themselves are unchanged.

- The assumed extra time was described as if it were a mean, but it shifts the **median**. Simulated times are skewed, so the mean rises by more: 35.15 seconds instead of 30 in scenario D, and 23.4 instead of 20 in scenario B and the synthetic dataset. Scenarios A and C add no time and are not affected.
- Labels in `results/`, the README, the data dictionary and the code now give the mean, with the median beside it. No probability, interval or sample size changed.
- One test checked the error rate for the time margin at 30 seconds of median shift, which is above the margin. It now checks a mean shift of exactly 30 seconds.
- The rule on more than 10% of reviewers dropping out in block 2 is applied by hand. The protocol and the analysis output now say so.

## 0.1.0 (27 December 2026)

First public draft: protocol, error codebook, example drafts, simulation, analysis code and tests. No participants, no data, no results.
