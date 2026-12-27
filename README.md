# When a tool flags errors, what do reviewers stop seeing?

A study protocol, with its analysis code, on how people check AI-written marketing drafts.

> **Stage: draft protocol, v0.2.0 (27 December 2026).**
> No participants have been recruited. The **measurement audit** is complete. There are no human findings. The protocol has not been preregistered and has not had an ethics review. Every number in this repository comes from a simulation or from invented data.

Led by **Stamatios Kalogeropoulos**, founder of [Social Growth](https://socialgrowth.gr).

## The question

An AI tool writes a draft and a person approves it. To help that person, a second tool marks passages that look wrong. Those marks can help with the errors the tool catches. They can also pull attention away from the errors it overlooks.

**A concrete example.** The price and the date are wrong. I spot the price. If I send the post back and name only the price, I miss one error. If I correct the price and approve the wrong date, I still miss one. Only the second decision passes a wrong date through approval.

[Reproduce the eight-draft example](DRY_RUN.md) · [Read the measurement audit](audit/) · [Technical report SG-TR-2026-01 (DOI)](https://doi.org/10.5281/zenodo.25691583) · [Interpret all four questions](REPORTING.md) · [Earlier studies](RELATED_WORK.md) · [Try a review](https://socialgrowthgr-ship-it.github.io/socialgrowthgr-ship-it/) · [Follow-up on creative work](trailer/)

We ask four questions about how people review each assigned draft:

1. Do reviewers miss fewer errors overall, counting also the new errors they introduce on approvals?
2. Do reviewers miss more of the errors the tool overlooked?
3. How many correct drafts are wrongly sent back?
4. How much time does a review take?

## The design in short

| | Block 1 | Block 2, at least 24 hours later |
|---|---|---|
| **Control group** | 8 drafts, checklist | 8 new drafts, same checklist |
| **Flags group** | 8 drafts, checklist | 8 new drafts, same checklist, **plus the tool's marks** |

- **Both groups use the same checklist on the same drafts.** The marked interface includes its practice and instructions.
- **Nobody goes back to unmarked drafts after seeing marks,** so a habit learned from them cannot affect the comparison.
- **Every seeded error takes a turn at being overlooked.** Three versions of the marks each hide a different third of the errors.
- **Two of the eight drafts in each set are clean.** They show how often correct work is rejected.
- **All brands are fictional.** The errors are planted and listed in advance.

The full plan is in [PROTOCOL.md](PROTOCOL.md). A worked example is in [materials/example_drafts.md](materials/example_drafts.md).

## How we avoid overclaiming

- **Reviews are not independent of each other.** One reviewer judges many drafts, and many reviewers judge the same draft. The standard errors allow for both.
- **"No significant difference in time" never becomes "the same time".** In a simulated world where the marks add about 35 seconds a draft on average, a 24-person study would miss that 89% of the time. The code can say that the extra time is below a margin fixed in advance, or that there is no conclusion.
- **The wording is limited in advance.** `study/analyze.py` returns the only statements the protocol allows. The command-line report checks supplied starter counts and withholds the primary verdict if those counts are missing.

## How many reviewers it needs

The provisional plan is 72 reviewers who finish both blocks. If the simulation's assumptions hold, that gives about an 81% chance of detecting a drop from 1.13 to 0.87 defects per draft. If the marks also make unmarked errors harder to spot, the chance of detecting a smaller overall improvement falls to 36% in scenario B. Neither calculation powers a claim about approvals. See [results/POWER.md](results/POWER.md) for other sizes and scenarios.

## Run it

You need Python 3.12 or later.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python scripts/make_synthetic_data.py     # rebuilds data/synthetic_*.csv
python scripts/analyze.py                 # analyses the invented data
python scripts/power.py                   # rebuilds results/, under a minute
python scripts/assign.py --reviewers 72 --seed 1
python audit/approval.py                 # exact synthetic approval bounds
python trailer/trailer_plan.py           # separate planning simulation
```

The seeds are fixed. The automated checks rebuild the synthetic data and the simulation tables, and fail if they differ from the published files.

## What is here

| Path | Contents |
|---|---|
| [PROTOCOL.md](PROTOCOL.md) | Design, outcomes, analysis, decision rules and open items |
| [ERROR_CODEBOOK.md](ERROR_CODEBOOK.md) | The six error types and how each review is scored |
| [ETHICS_AND_DATA.md](ETHICS_AND_DATA.md) | What must happen before recruitment, and how data is handled |
| [LIMITATIONS.md](LIMITATIONS.md) | What this study cannot show |
| [AI_USE.md](AI_USE.md) | How AI assistants were used to prepare this |
| [data/](data/DATA_DICTIONARY.md) | Column definitions and an invented dataset |
| `study/`, `scripts/`, `tests/` | Assignment, simulation, analysis and tests |

## Help us improve it

We would most like comments on the error types, the time margin and the analysis. Please open an issue. Do not post real client material or personal data.

To cite this work, use [CITATION.cff](CITATION.cff). The code and documents are under the [MIT License](LICENSE).

---

## Περίληψη στα ελληνικά

Ένα εργαλείο AI γράφει ένα κείμενο και ένας άνθρωπος το εγκρίνει. Ένα δεύτερο εργαλείο σημειώνει όσα μοιάζουν λάθος. Η έρευνα εξετάζει αν οι σημειώσεις αυτές βοηθούν, ή αν κάνουν τον άνθρωπο να μη βλέπει τα λάθη που το εργαλείο δεν έπιασε. Μετράμε επίσης πόσα σωστά κείμενα απορρίπτονται άδικα και πόσο χρόνο παίρνει ο έλεγχος.

**Στάδιο: σχέδιο πρωτοκόλλου.** Δεν υπάρχουν ακόμη συμμετέχοντες ή αποτελέσματα για ανθρώπους. Ολοκληρώσαμε έναν έλεγχο της μέτρησης. Ένα λάθος που μένει σε κείμενο το οποίο επιστρέφεται για αλλαγές δεν έχει την ίδια συνέπεια με ένα λάθος που εγκρίνεται. Γι’ αυτό μετράμε πλέον τα δύο χωριστά. Όλοι οι αριθμοί προέρχονται από προσομοιώσεις ή επινοημένα δεδομένα. Πριν ξεκινήσει η συλλογή δεδομένων χρειάζονται έλεγχος δεοντολογίας, πιλοτική δοκιμή και προεγγραφή.

Επικεφαλής είναι ο Σταμάτης Καλογερόπουλος, ιδρυτής της Social Growth.
