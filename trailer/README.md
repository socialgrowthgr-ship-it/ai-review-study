# Where should a creator spend three minutes?

**Social Growth Research · Proposed follow-up · Planning simulation only**

A game trailer has a clear opening but a weak sequence of shots. The next brief has the opposite problem. If a creator gets three minutes to intervene, can four past assignments tell us where those minutes will help on the next four?

The experiment would compare a personalised choice of editing stage with the strongest single stage on the same calibration briefs. It would test whether a creator’s advantage transfers to new material. No one has taken part. All scores, model variation and judge ratings here come from a Python simulation. No model was run to produce the simulated scores.

## A pilot we could run

Twelve creators would each prepare eight short **written trailer treatments**, each consisting of a one-sentence concept and a six-shot sequence. The proposed output is a plan for a trailer. Audience response to a finished video would require a separate study.

| Set | Fictional game ideas |
|---|---|
| Calibration | C1 Restore a lighthouse by arranging shadows. C2 Deliver parcels by gliding across rooftops. C3 Grow a garden on a moving train. C4 Repair a town’s clocks before sunrise. |
| Evaluation | E1 Guide a floating market through a storm. E2 Tune an underground orchestra with echoes. E3 Race along bridges that fold behind you. E4 Map an island with a kite. |

These are public examples. The simulation uses only brief IDs. A real study would need distinct, matched, unpublished briefs with the same constraints on length, assets and complexity.

1. **Keep the resources constant.** Model A proposes a concept. Model B turns it into six shots. The creator gets exactly 180 seconds either to edit A’s concept before B runs or to edit B’s shot list after it runs. Use the same two calls, versions, instructions, generation limits and overall time allowance in both workflows. Log actual time and spend. No extra attempts.
2. **Calibrate on four briefs.** Each creator edits one concept and one shot list in each pair of briefs. For each pair, randomly choose six creators to start with the concept and six to start with the shots. Use the opposite stage for the second brief. Balance assignments by brief and randomise presentation order within each pair.
3. **Freeze the two rules.** The fixed rule picks the stage with the higher mean final score across the 48 calibration treatments, breaking ties in favour of concept. The personal rule picks the higher mean for that creator, with ties going to the fixed rule. No refitting after viewing evaluation work.
4. **Compare on four new briefs.** Each creator gets the personal rule twice and the fixed rule twice. Randomly distribute two copies of each of the six possible schedules. Each brief then gets six creators per rule. Keep all assignments in the comparison, including cases where the rules prescribe the same action. Tell creators only which stage to edit.
5. **Score the whole treatment.** Three independent judges each assign 0–100 points using a rubric agreed before calibration. A candidate rubric gives 40 points for accurate communication of the game mechanic, 30 for narrative clarity and 30 for whether the shots can be produced from the brief. Judges see the brief and final treatment, with creator, model, stage and rule hidden. Use the mean of their ratings. The simulator represents those totals directly.

For each creator, subtract the mean score on the two fixed assignments from the mean on the two personal assignments. Average the 12 differences. That is the **held-out estimate** available from a completed pilot. The 48 evaluation treatments share creators and briefs. The 144 evaluation ratings are repeated measurements, with only four new briefs supporting transfer.

## What happens under three different assumptions?

Simulated pilots only · 5,000 runs · seed 20261227

Personal and fixed stage differ for 39.1% of creators.
Stage changes between calibration halves for 38.3% of creators.

| Creator advantage | Mean estimate | Mean expected gain | SD | Positive estimates | Personal regret | Fixed regret |
|---|---:|---:|---:|---:|---:|---:|
| Persists | +0.875 | +0.871 | 1.534 | 71.0% | 0.680 | 1.550 |
| Disappears | -0.654 | -0.658 | 1.463 | 32.2% | 0.792 | 0.134 |
| Reverses | -2.183 | -2.187 | 1.550 | 7.6% | 3.737 | 1.550 |

All score differences are points on the 0–100 scale. **SD** is the spread of single-pilot estimates across simulations. The percentage above zero counts even tiny positive estimates. It is neither statistical power nor a probability of success in practice. The Monte Carlo standard error of each mean estimate is about 0.022 points, calculated as SD divided by the square root of 5,000.

**Expected gain** uses both stage scores that the simulator can compute for the same creator and brief before model and judge noise. **Regret** is the expected score lost relative to always picking the better stage for that specific creator and brief with perfect knowledge of both expected scores. The benchmark is available only in the simulation. Neither rule sees it. Before rounding, fixed regret minus personal regret equals expected gain.

Why does personalisation lose when the speciality disappears? The simulation preserves a two-point average advantage for concept editing. A personal rule trained on past differences can still send people to shots after those differences vanish. Even then, roughly one in three simulated pilots yields a positive estimate.

**The practical risk is making a lasting decision from two examples per stage.** The 38.3% instability measure compares two separate decisions learned from the first and second calibration pairs. Those decisions each use less data than the final four-brief rule. To measure how often the full rule changes, we would need a second independent set of four calibration briefs.

## How to reproduce the calculation

Run from this directory with Python 3.12. The script uses the standard library only.

```sh
python3 -m unittest -v
python3 trailer_plan.py --trials 5000 --seed 20261227
```

The [script](trailer_plan.py) gives each creator a baseline of 60 plus an integer drawn uniformly from −5 to 5. Add a brief offset from −4 to 4 and a creator-by-brief offset from −3 to 3. All ranges here are inclusive and uniform.

The expected **concept score minus shot score** is

```text
2 + persistence × creator speciality + brief effect
```

Each of −8, −4, −2, 2, 4 and 8 is randomly assigned to two creators. Each set randomly permutes the four brief effects −2, 0, 0 and 2. Persistence is 1 in calibration and either 1, 0 or −1 in evaluation. Add half the gap to the baseline for concept and subtract half for shots. For each stage add one model-output disturbance from −6 to 6 shared across judges, plus independent judge errors from −6 to 6. The same allocation and noise draws are reused across scenarios to isolate the change in persistence. Every parameter is a planning assumption.

The [tests](test_trailer_plan.py) check balance, tie handling, separation of briefs, hand-calculated outcomes, regret identities and reproducibility. The simulator assumes complete work, independent rating errors and no learning between assignments. Before any human pilot we would need independent review, appropriate ethics review and consent, a compensation plan, a tested rubric, a rule for missing work, and a registered analysis accounting for the actual assignment design. The pilot could inform a larger trial. It cannot certify a production workflow.

## A separate test of model roles

Swap the models so B proposes the concept and A writes the shots. Keep two calls and the same human time allowance, counterbalance the order of role assignments and evaluate on fresh material. If a creator’s preferred stage follows the weaker model, the apparent specialisation may depend on the pairing. This comparison is outside the three simulations above.

**Research direction** · Stamatios Kalogeropoulos, Social Growth. The pilot concept was developed in discussion with ChatGPT 6.3 Astra, Claude and Gemini. Gemini suggested the separate model-role swap. AI assistance also supported the simulation code, tests and documentation.
