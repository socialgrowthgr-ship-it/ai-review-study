# How many errors would reach the customer?

**Software test · 27 December 2026 · Social Growth Research**  
All decisions below are invented. The test checks the arithmetic. It provides no evidence about how people behave.

An editor checks eight drafts. Six get approved and two go back. Three errors count against the review. How many get through approval?

| What happened | Errors counted | Errors approved |
|---|---:|---:|
| One existing error was missed in a draft that went back | 1 | 0 |
| Another existing error survived in an approved draft | 1 | 1 |
| The editor introduced one new error in a different approved draft | 1 | 1 |
| **Total** | **3** | **2** |

Now approve the draft in the first row and return a different draft in which every seeded error was found. Keep the two clean drafts' decisions fixed. The same six approvals now let three errors through. The reviewer missed the same errors, made the same edits and spent the same time.

## Run the check

From the repository root with its [dependencies](requirements.txt) installed, run

```sh
python -m unittest discover -s tests -p test_delivery.py -v
```

[Four tests](tests/test_delivery.py) construct both tables from the public assignment rules, write temporary CSV files, load them through the study validator and count approvals. They need no participant materials. The first run covers all 12 combinations of group, second draft set and flag pattern, with two blocks per simulated reviewer. That gives 192 decisions and 432 error labels. This is a separate test from the [576-review measurement audit](audit/).

### Expected totals for block two

Each group has 48 assigned drafts, 36 approvals and 18 errors on the primary measure. Only the placement of return decisions changes across runs.

| Reassignment | Approved errors, checklist only | Approved errors, checklist + flags | Difference, flags minus checklist |
|---|---:|---:|---:|
| Neither group | 12 | 12 | 0 |
| Flags group only | 12 | 18 | +6 |
| Checklist group only | 18 | 12 | −6 |

All four study measures stay fixed for each reviewer. In the example above the return counts change **by draft**, while each reviewer still returns two drafts. This matters because holding counts fixed for every draft as well can narrow the range. The [full audit](audit/) examines that additional restriction separately.

The last two tests remove a required error label and assign a newly introduced error to a returned draft. Both inputs must fail validation. A passing run checks these cases only. It cannot certify the editing interface, human judgement or the study's statistical power.

## A decision rule for our own work

Before changing a review tool, show three counts over the same assigned drafts. How many were approved? How many approvals contained an error? How many errors did they contain in total? Report how long reviews took and how often good drafts were returned alongside these counts. Returning everything would eliminate errors at the point of approval and deliver nothing.

[Read the study plan](PROTOCOL.md) · [Reporting guide](REPORTING.md) · [Technical report and interactive example](https://socialgrowthgr-ship-it.github.io/socialgrowthgr-ship-it/review/)

### Για την ομάδα της Social Growth

Από τα οκτώ κείμενα ενέκρινα έξι. Μου ξέφυγαν δύο λάθη και πρόσθεσα ένα ακόμη. Πόσα από τα τρία έφτασαν στον πελάτη; Στο πρώτο παράδειγμα πέρασαν δύο. Αρκεί να αλλάξω ποιο κείμενο επιστρέφω για να περάσουν και τα τρία, με την ίδια βαθμολογία και τον ίδιο χρόνο. Για κάθε παρτίδα κρατάμε χωριστά πόσα κείμενα εγκρίναμε, πόσα από αυτά είχαν λάθος και πόσα λάθη περιείχαν συνολικά. Το παράδειγμα δοκιμάζει τους υπολογισμούς με επινοημένες αποφάσεις.
