# Can the review score improve while more errors get approved?

**Yes, in a constructed example.** The primary score alone cannot tell us how many errors would pass the approval step. We checked this property using the [v0.1.1 synthetic files](https://github.com/socialgrowthgr-ship-it/ai-review-study/tree/62df3e33a3c2f6afaaa8e2aeb0b62d02cbd90250/data). No people took part. This is a measurement check, with no estimate of human behaviour.

A caption has the wrong price and the wrong date. I send it back and mention only the price. I missed the date, so my review score counts one error. I approved no text. If I fix the price and approve the caption with the wrong date, my score is still one. This time one error passed review.

## What the score counts

Under the [codebook](../ERROR_CODEBOOK.md), a missed error on a returned draft counts towards Q1. New errors count only on approved drafts. This gives an exact identity for any group of reviews.

**Q1 total = errors in approved drafts + missed errors in returned drafts.**

Here are the raw counts in the invented second block. Both arms include 36 simulated reviewers with eight drafts each.

| Count | Checklist | Checklist with marks |
|---|---:|---:|
| Assigned drafts | 288 | 288 |
| Approved drafts | 257 | 247 |
| Approvals with at least one error | 158 | 143 |
| Errors in approved drafts | 262 | 221 |
| Missed errors in returned drafts | 27 | 44 |
| Q1 total | 289 | 265 |

Dividing the last row by 288 recovers the [unadjusted group means](../results/synthetic_example_output.json). These raw counts serve a different purpose from the baseline-adjusted comparison in the [protocol](../PROTOCOL.md).

## What can change while Q1 stays fixed?

Keep every scored miss and newly introduced error on the same review. Keep all clean-draft decisions, the number of returns per reviewer, the times and the baseline fixed. A draft with a newly introduced error must remain approved. On the other drafts, vary which ones are sent back. A caught error can represent either a correction on approval or a reason given on return.

All four study outcomes stay fixed. The following ranges give the **smallest and largest attainable counts of errors in approved drafts**. The last column subtracts the checklist count from the count with marks. Negative values favour marks. Both arms always have 288 assigned drafts.

| Restrictions on decisions | Checklist | With marks | Difference |
|---|---:|---:|---:|
| As above | 239 to 284 | 195 to 252 | −89 to +13 |
| Also keep decisions fixed whenever every seeded error was missed | 240 to 283 | 196 to 248 | −87 to +8 |
| Instead, also preserve the number of returns for each individual draft | 243 to 278 | 202 to 237 | −76 to −6 |

For example, the first row allows 252 approved errors with marks and 239 without. The Q1 totals still favour marks by 24 errors. Fixing the return count for each draft rules out this reversal in these files. **Which drafts get returned matters.**

The program enumerates each reviewer's possible sets of returns. For the last row, it tracks cumulative return counts by draft and retains the minimum and maximum approved errors for each vector of counts. The two draft sets and the two arms can be combined independently. An exhaustive check on a small example verifies this calculation.

These ranges are logical extremes under stated constraints. They give no probabilities or confidence intervals. The exercise varies decisions in the coded tables only. It cannot say whether people would give the necessary reasons, make the corresponding edits or take the same time. It does not model later revisions, final publication or the relative cost of mistakes.

## Decision before registration

1. Keep Q1 as the primary measure of review performance. Describe it as **missed and introduced errors per assigned draft**. Avoid inferring how many errors reached an audience.
2. Report **errors in approved drafts per assigned draft** alongside the approval rate and the number of approvals with any error. Keep these descriptive. Rejecting everything gives zero approved errors and zero usable drafts.
3. For Social Growth, log the approval decision separately from the corrections. A check on the approved version can reveal a remaining price or date error. A separate comparison with the published version can reveal a later change.

## Reproduce

From the repository root, using only the Python 3.12 standard library, run

```sh
python audit/approval.py
python -m unittest discover -s audit -v
```

The script verifies both input files against the published synthetic version and prints aggregate counts and exact ranges. It will refuse other data.
