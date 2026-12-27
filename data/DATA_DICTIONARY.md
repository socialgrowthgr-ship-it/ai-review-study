# Data dictionary

**Both CSV files in this folder are invented.** `scripts/make_synthetic_data.py` generates them so that the analysis can be tested. They say nothing about real reviewers.

The invented world assumes that marks help with the errors they point at, make overlooked errors harder to notice, and add about 23 seconds per draft on average (20 at the median). The analysis finding such patterns shows only that the code works.

## `synthetic_reviews.csv`

One row per reviewer and draft.

| Column | Values | Meaning |
|---|---|---|
| `reviewer_id` | `R001`... | Code for the reviewer |
| `arm` | `control`, `flags` | Group |
| `mask` | 0, 1, 2 | Version of the marks. Control reviewers have one but never see it. |
| `block` | 1, 2 | 1 is the baseline, 2 is the comparison |
| `position` | 1–8 | Order of the draft within the block |
| `draft_id` | `S1-D1`...`S2-D8` | Set and draft. D1 and D2 are clean. |
| `flags_shown` | 0, 1 | 1 only for the flags group in block 2 |
| `completed` | 0, 1 | Whether the review was submitted |
| `active_seconds` | above 0 | Active review time |
| `decision` | `approve`, `send_back` | The reviewer's decision |
| `introduced_errors` | 0, 1, 2... | New errors in the released text. Always 0 if sent back. |

If `completed` is 0, the last three columns are empty.

## `synthetic_errors.csv`

One row per reviewer and seeded error.

| Column | Values | Meaning |
|---|---|---|
| `reviewer_id` | `R001`... | Code for the reviewer |
| `draft_id` | `S1-D3`...`S2-D8` | The draft that contains the error |
| `error_id` | `S1-D3-E1`... | The seeded error |
| `missed` | 0, 1 | 1 if it was neither corrected nor named as a reason for sending the draft back |

`study/data.py` checks both files and stops at the first inconsistency.

The command-line report reads aggregate starter counts separately. See [REPORTING.md](../REPORTING.md) for definitions, denominators, the attrition gate and simulation assumptions. Score only records from completed reviews. Keep both sets of assigned rows for all enrolled reviewers including non-returners, with incomplete rows marked 0. Keep participant records outside this repository.
