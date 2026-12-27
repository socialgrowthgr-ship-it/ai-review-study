# What does a reviewer do with the part nobody marked?

**Research note · 27 December 2026**  
A selective review for the [draft protocol](https://github.com/socialgrowthgr-ship-it/ai-review-study/blob/v0.1.1/PROTOCOL.md). The examples below are hypothetical. We have no participant results.

The brief says €49. The draft says €59 and sends customers to the wrong page. The tool underlines the price. A reviewer fixes it and approves the draft. Would that same reviewer have caught the wrong link without the underline?

We cannot observe both decisions from one person on a fresh reading of the same draft. We can compare different reviewers working from the same brief. In one version the tool marks only the price. In another it marks only the link. That way, either error can be the one a reviewer has to catch without a prompt.

## What earlier studies already tested

The closest precedent we found is a study of editing. Meyer and Koch asked whether highlighting some passages made writers overlook other problems, and measured the time required. Their result on overlooked problems was inconclusive. The open question for us is what happens when someone has to check a factual brief, edit a draft and take responsibility for an approval decision.

| Study | What the researchers found | What it changes here |
|---|---|---|
| [Galletta et al., 2005](https://doi.org/10.1145/1070838.1070841), Figs. 1 and 3 | With spell-checking on, fewer flagged errors went uncorrected. The higher verbal ability group left more of the checker’s misses uncorrected. | Separate performance on marked and unmarked errors. An overall score can hide a cost. |
| [Meyer & Koch, 2016](https://aclanthology.org/W16-0505.pdf#page=8), pp. 49–50 | In a German editing pilot, people changed more correct passages after false alarms. The difference in edits at unmarked problems was uncertain (*p* = .17). | Score the consequences of an edit. A harmless rewording and a newly wrong price have different consequences. |
| [Gadala, Strigini & Ayton, 2021](https://arxiv.org/abs/2106.13544), preprint | Which simulated spell-checker threshold worked better depended on the editor’s ability and the difficulty of the passage. | A single level of tool accuracy cannot establish the best threshold for different reviewers. |
| [Moher, Delos Reyes & Drew, 2024](https://doi.org/10.1186/s41235-024-00587-1) | In visual search, misleading cues from a usually predictive aid led to more misses and faster decisions on target-absent trials. The pattern differed for a less predictive aid. | Early stopping is plausible. Text review time alone cannot tell us where someone looked. |
| [Spatharioti et al., 2025](https://doi.org/10.1145/3706598.3714082), experiment 2 | Highlighting uncertainty improved decisions on a difficult search comparison. Accuracy was already high on the easier ones. | Test for benefits as well as harms. Choosing an answer and deciding whether to approve copy are different tasks. |

## How a better total can hide a worse decision

In each eight-draft set, the simulated tool marks 12 of 18 planted errors and six correct passages. Each planted error goes unmarked in one of three versions. Control reviewers receive an unseen version for scoring. We therefore compare the **same designated errors** across groups. That matters if some errors are inherently harder to find.

Consider two invented review records with the same version.

| Block 2 | Missed among the 12 designated for marking | Missed among the six overlooked | New errors | Defects per draft |
|---|---:|---:|---:|---:|
| Checklist alone | 6 | 2 | 0 | 8/8 = 1.00 |
| Checklist plus marks | 1 | 4 | 1 | 6/8 = 0.75 |

The second reviewer has two fewer defects overall and twice as many misses among overlooked errors. This arithmetic explains why we ask both questions. It gives no estimate of the treatment effect. The [analysis plan](https://github.com/socialgrowthgr-ship-it/ai-review-study/blob/v0.1.1/PROTOCOL.md#7-analysis) adjusts for baseline and draft set. Only the overall score is confirmatory.

The [scoring rules](https://github.com/socialgrowthgr-ship-it/ai-review-study/blob/v0.1.1/ERROR_CODEBOOK.md) give credit for correctly naming an error when returning a draft. A returned draft has no released text. The score therefore measures performance across all reviews. It cannot tell us how many incorrect ads reached customers.

## What would change our interpretation?

- **A useful reminder.** If marks reduce total defects and reviewers also miss fewer overlooked errors, the prediction that marks divert effort from those errors loses support.
- **A trade-off.** If defects fall while misses on overlooked errors rise, the two outcomes point in opposite directions. A decision about deployment would then need evidence on the severity of the remaining errors. Here a broken link and a wrong price each count once.
- **A lower threshold for sending work back.** More returns of clean drafts would be consistent with greater caution. Both clean drafts carry false alarms in the marked condition. A separate experiment would need clean drafts with and without a false alarm within the same interface to isolate its effect.

Wide intervals can leave all three accounts open. The comparison includes flagged practice, instructions and marks. Reviewers’ decisions cannot distinguish trust in the tool from visual distraction or stopping early. A later experiment could randomise whether marks appear immediately or after an independent first pass, giving both groups the same time budget.

## Who should do the next step?

A person has one spare minute. Should they rewrite the headline or check the offer? The answer depends on what the available models can do in their place and how much time a handoff costs.

[Fügener et al. (2022)](https://doi.org/10.1287/isre.2021.1079) found that the direction of delegation mattered in image classification. [Ju and Aral’s Pairit preprint](https://arxiv.org/abs/2503.18238v4) reported stronger copy but weaker images for human–AI pairs relative to human pairs. [RouteLLM](https://openreview.net/pdf?id=8sSqNntaMr) learned to choose between models using preference data. [Demirer et al. (2026)](https://doi.org/10.3386/w34859), in a working paper, show how coordination costs can reverse the preferred assignment of a step evaluated in isolation.

A separate study could estimate the value of scarce human time on practice briefs, freeze the allocation rule, then randomly assign new briefs to that rule or the best fixed workflow identified in practice. Give both workflows the same people, models, human time allowance, model spending limit and final approval requirement. Count handoffs and rework against those limits. Compare the share of **all assigned briefs** that yield a correct, approved draft by the deadline. Missing the deadline counts as a failure. Score originality separately and blind judges to the workflow.

If the fixed workflow costs less and the interval for the difference between workflows rules out an unacceptable drop in successful briefs, the case for switching becomes weaker. The acceptable drop must be set in advance. Even a clear win over that workflow would only establish the benefit of that allocation rule. A stronger claim that the team beats either party alone would need separate human-only and AI-only benchmarks on comparable offline tasks, as the [Vaccaro et al. (2024) meta-analysis](https://doi.org/10.1038/s41562-024-02024-1) illustrates.
