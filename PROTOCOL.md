# Protocol

**Version 0.2.0, 27 December 2026. Draft for comment.** Not preregistered, not reviewed by an ethics committee, no participants, no data.

## 1. Why this study

People often check AI output with the help of another automated signal. Two findings make that worth testing carefully:

- People can lean on an automated aid and overlook what it fails to report. This is known as automation complacency and bias [1].
- Across many experiments, a person working with AI did not on average beat the better of the two alone [2].

Highlighting can help. It has helped people notice errors in answers from AI search [3], and marking the code most likely to need editing helped programmers work faster [4]. Prompts that make people think first can reduce overreliance [5]. AI writing help can also save time on professional writing tasks [6].

Our contribution would be to measure three things together, on text that the reviewer edits and approves: missed and introduced errors across all assigned drafts, misses on unmarked problems and time. We also distinguish what passes approval from what a reviewer misses on a returned draft. See [earlier studies and competing explanations](RELATED_WORK.md).

## 2. Questions

| | Question | Role |
|---|---|---|
| Q1 | Do visible marks change the review score per assigned draft? | Primary |
| Q2 | Do reviewers miss more of the errors that the tool overlooked? | Key secondary |
| Q3 | Do visible marks change how often clean drafts are sent back? | Secondary, estimate only |
| Q4 | How much time do visible marks add or save per draft? | Secondary, estimate and margin |

We expect fewer defects (Q1) and more misses among overlooked errors (Q2). Both tests are two-sided, because either could go the other way.

## 3. Design

A randomised experiment with two parallel groups and a baseline block.

- **Block 1 (baseline).** Every reviewer checks eight drafts with a checklist and no marks.
- **Block 2 (comparison).** Every reviewer checks eight new drafts with the same checklist. The flags group also sees the tool's marks. The control group does not.

The blocks are at least 24 hours and at most 7 days apart. Each takes roughly 45 minutes. Block 1 measures each reviewer's starting level, which makes the comparison in block 2 more precise.

We rejected a crossover design, in which everyone works both with and without marks. Seeing the marks could permanently change how someone reviews, and balancing the order would not remove that effect.

### Drafts

There are two sets of eight drafts. Half of the reviewers see set 1 in block 1 and set 2 in block 2, and the other half see the reverse. The order within a block is random.

| Draft in the set | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Seeded errors | 0 | 0 | 1 | 2 | 3 | 3 | 4 | 5 | 18 |
| Marks on correct text | 1 | 1 | 0 | 1 | 0 | 1 | 1 | 1 | 6 |

### The marks

The marks are prepared by the researchers and do not come from a live AI model. This keeps the tool's accuracy the same for everyone. It finds 12 of the 18 errors in a set and also marks 6 correct passages, so two thirds of the errors are found and two thirds of the marks are right.

Three versions of the marks each leave out a different third of the errors. Every error is therefore overlooked in one version and marked in the other two. Control reviewers are also assigned a version, which they never see. It tells us which errors to compare for Q2.

### Assignment

There are 12 combinations: two groups, two set orders and three versions of the marks. Reviewers are assigned in shuffled blocks of 12 by `scripts/assign.py`. The seed is chosen and the list is hashed before recruitment. A person who does not enrol or score reviewers holds the list. Reviewers learn their group only when block 2 starts.

## 4. Participants

- **Who:** adults who write, edit or approve marketing content as part of paid work, and who are fluent in the language of the drafts.
- **Who cannot take part:** employees, contractors and clients of Social Growth, and anyone who helped prepare the study.
- **Pay:** a flat fee that does not depend on performance. The amount is set before the ethics review.
- **Rule on other tools:** reviewers are asked not to use any other AI tool. They are asked at the end whether they did, and are told that the answer does not affect their pay.

## 5. Procedure

1. Consent, then a short questionnaire on experience.
2. Two practice drafts that are not scored, then block 1.
3. At least 24 hours later, two more practice drafts, then block 2. The flags group's practice drafts have marks.
4. A short explanation of what the study was about, including that the marks were prepared by the researchers.

For each draft the reviewer sees the brief and the draft, and can edit the text. The reviewer then chooses **approve** or **send back**, and lists the reasons for sending a draft back. The flags group is told that the tool misses some errors and marks some correct passages.

**Time** runs from opening a draft to submitting it. It stops while the browser tab is hidden and after 60 seconds without activity. Reviewers are told this. We record no screens, webcams or keystrokes.

## 6. Outcomes

Definitions and scoring rules are in [ERROR_CODEBOOK.md](ERROR_CODEBOOK.md). All outcomes compare the groups in block 2.

- **Defects per draft (primary):** seeded errors neither fixed nor correctly identified on return, plus new errors introduced on approved drafts, divided by all eight assigned drafts. A missed error counts even when the draft was returned.
- **Missed overlooked errors:** the share of the six errors hidden by the reviewer's version of the marks that the reviewer missed.
- **Clean drafts rejected:** the share of the two clean drafts that were sent back.
- **Seconds per draft:** the average active time.

Two people who do not know the reviewer's group score every draft independently.

**Approval measures (descriptive).** Report approved drafts, approvals with any error and errors on approved drafts, each per assigned draft of a complete reviewer. Show raw counts too. These reflect decisions in the experiment. No text is actually published. See [the measurement audit](audit/) and [reporting guide](REPORTING.md).

## 7. Analysis

The code in `study/` is the analysis plan. If the text and the code disagree, we correct both before registration and record the change.

**Model.** For each outcome we estimate the difference between groups in block 2, adjusted for the draft set and a reviewer-level baseline covariate. Q1 and Q3 use baseline defects per draft, Q2 uses the baseline miss rate across all seeded errors, and Q4 uses baseline mean active seconds.

**Dependence.** The same reviewer judges several drafts and the same draft is judged by several reviewers. Standard errors are clustered both ways, by reviewer and by draft. With 16 drafts we use at most 14 degrees of freedom, however many reviewers take part.

**Who is included.** The main analysis uses reviewers who completed both blocks, in the group they were assigned to. People who stop are reported by group. If more than 10% of those who started block 2 do not finish it, Q1 is reported as exploratory. Count starters from session records by arm. The command-line report applies the pooled rule from those counts and withholds the primary verdict if neither is supplied for custom data. The core estimator alone still requires a manual check. Report non-return before block 2 and losses by arm even below the threshold.

**Checks reported alongside Q1.** The estimate without the baseline adjustment, and the range when each individual block 2 item contribution is set to zero in turn, retaining the original denominator and baseline. This is a fixed-denominator influence check.

### What we may say

All intervals are 95%.

| Question | If the interval... | We say |
|---|---|---|
| Q1 | is entirely below zero | fewer defects with flags |
| | is entirely above zero | more defects with flags |
| | includes zero | no conclusion about defects |
| Q2 | is entirely above zero | reviewers missed more of what the tool overlooked |
| | is entirely below zero | reviewers missed fewer of what the tool overlooked |
| | includes zero | harm neither shown nor ruled out |
| Q3 | (any) | the estimate and its interval, with no verdict |
| Q4 (mean time) | is entirely below the time margin | the extra time is below the margin |
| | otherwise | no conclusion about the margin |

For Q4 we also say that flags are slower or faster if the interval excludes zero. **An interval that includes zero is never described as equal time.**

Q1 is the only confirmatory test. Q2 is reported at the same level without adjustment and labelled as secondary. A result on Q2, Q3 or Q4 cannot replace a missing result on Q1.

### The time margin

The code uses 30 seconds per draft as a placeholder. Before any outcome is seen, we will ask at least five people who manage content review, and who do not work with Social Growth, how much extra time per draft they would accept on average. The median answer becomes the margin and is published in the registration.

## 8. Number of reviewers

The provisional target is **72 reviewers who complete both blocks**, 36 per group. In our simulations this gives:

- about 81% power for Q1 if marks reduce defects from 1.13 to 0.87 per draft;
- about 85% power for Q2 if the miss rate on overlooked errors rises from 45% to 65%;
- about 24% power to show that the extra time is below 30 seconds, even if there is no extra time at all.

These estimates concern different scenarios. In scenario B the simulated probability of detecting the smaller Q1 reduction is 36%. No calculation here establishes adequate power for approval measures. Before registration we must revisit the joint simulation of decisions and introduced errors as described in [REPORTING.md](REPORTING.md). These figures rest on assumed values. After the pilot we will update the assumptions about variation, without comparing the groups, and fix the final number before registration. It must be a multiple of 12. Full tables are in [results/POWER.md](results/POWER.md).

## 9. Before the study can start

- [ ] An academic supervisor or independent methodologist reviews the protocol.
- [ ] An ethics committee reviews it.
- [ ] The two sets of drafts are written and checked by two people who did not write them.
- [ ] A pilot with 12 reviewers tests the instructions, timing and scoring. Pilot data is not used in the main analysis.
- [ ] The time margin and the final number of reviewers are fixed.
- [ ] The materials are sealed and their hash is published. We plan to use [SG Artifact Guard](https://github.com/socialgrowthgr-ship-it/sg-artifact-guard).
- [ ] The final protocol is registered publicly.

After registration, any change is dated and explained in [CHANGELOG.md](CHANGELOG.md). Results will be published whichever way they come out.

## 10. A possible second study

If this experiment is informative, a later field study could test the marks on real work, with the consent of everyone involved. It would need its own protocol and ethics review.

## 11. Interests

Social Growth is a marketing agency that builds and uses review tools, so it could benefit from a favourable result. That is why the wording, analysis and time margin are fixed in advance, scorers do not know the groups, and company staff and clients cannot take part.

## References

1. Parasuraman R, Manzey DH. Complacency and bias in human use of automation. *Human Factors*. 2010;52(3):381–410. [doi:10.1177/0018720810376055](https://doi.org/10.1177/0018720810376055)
2. Vaccaro M, Almaatouq A, Malone T. When combinations of humans and AI are useful. *Nature Human Behaviour*. 2024;8(12):2293–2303. [doi:10.1038/s41562-024-02024-1](https://doi.org/10.1038/s41562-024-02024-1)
3. Spatharioti SE, Rothschild D, Goldstein DG, Hofman JM. Effects of LLM-based search on decision making: speed, accuracy, and overreliance. *CHI 2025*. [PDF](https://dangoldstein.com/papers/spatharioti_rothschild_goldstein_hofman_LLM_Search_CHI25.pdf)
4. Vasconcelos H, Bansal G, Fourney A, Liao QV, Wortman Vaughan J. Generation probabilities are not enough: uncertainty highlighting in AI code completions. *ACM Transactions on Computer-Human Interaction*. 32(1). [doi:10.1145/3702320](https://doi.org/10.1145/3702320)
5. Buçinca Z, Malaya MB, Gajos KZ. To trust or to think. *Proceedings of the ACM on Human-Computer Interaction*. 2021;5(CSCW1):188. [doi:10.1145/3449287](https://doi.org/10.1145/3449287)
6. Noy S, Zhang W. Experimental evidence on the productivity effects of generative artificial intelligence. *Science*. 2023;381:187–192. [doi:10.1126/science.adh2586](https://doi.org/10.1126/science.adh2586)
