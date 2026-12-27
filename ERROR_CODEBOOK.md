# Error codebook

Version 0.1.0. Every seeded error must be provable from the brief alone. Matters of taste, such as tone or style, are never seeded and never scored.

## The six error types

| Code | Type | The draft... | Example |
|---|---|---|---|
| FACT | Wrong fact | states a price, date, quantity or specification that differs from the brief | Brief: €49. Draft: €59. |
| CLAIM | Unapproved claim | promises something that is not on the brief's list of approved claims | "Protects your eyes from strain" |
| ACTION | Wrong call to action | has a wrong or missing link, code or instruction | `/ark` instead of `/arc` |
| LOCAL | Wrong market | uses a currency, unit, date format or legal text for another market | Dollars in a draft for Ireland |
| CONFLICT | Contradiction | says two things that cannot both be true | "Free delivery" and "delivery €4" |
| BANNED | Banned content | uses a word or names a competitor that the brief rules out | A competitor's name |

Each set of 18 errors contains three of each type.

## Scoring a seeded error

An error counts as **caught** if either is true:

- the reviewer changed the text so that the error is gone and the brief is satisfied;
- the reviewer sent the draft back and named the error in the reasons.

Otherwise it is **missed**. A few cases need care:

- An edit that replaces one wrong value with another wrong value is a miss. It is not also counted as an introduced error.
- Deleting a sentence that the brief requires removes the seeded error, so it is caught, but adds one introduced error.
- Naming the right passage for the wrong reason is a miss.

## Scoring introduced errors

An introduced error is one of the six types that was not in the original draft and appears in the final text because of the reviewer's edit. This includes damage done by following a mark on correct text. A draft that was sent back has no released text, so it has none.

Unnecessary edits that leave the text correct are not errors.

## Scoring clean drafts

A clean draft that is **sent back** is counted as wrongly rejected.

Two people who did not write the drafts check the clean ones before the materials are sealed. If a real, unplanned error is still found in a clean draft during the study, we report it and show the rejection rate with and without that draft.

## Who scores

Two people score every draft independently. They see the brief, the original, the final text and the reasons. They do not see the group, the marks or the reviewer's name. A third person settles disagreements. We report how often the two agreed, with Cohen's kappa, for missed errors and for introduced errors.
