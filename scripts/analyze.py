"""Analyse the two scored tables. No participant-level output is written to the repository."""
import argparse
import json
import math
from pathlib import Path

from _path import ROOT
from study.analyze import analyze
from study.data import load
from study.reporting import supplement

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--reviews", type=Path)
p.add_argument("--errors", type=Path)
p.add_argument("--time-margin-seconds", type=float)
p.add_argument("--started-control", type=int)
p.add_argument("--started-flags", type=int)
a = p.parse_args()
if (a.reviews is None) != (a.errors is None):
    p.error("provide both scored tables together")
if (a.started_control is None) != (a.started_flags is None):
    p.error("supply both block 2 starter counts together")
demo = a.reviews is None
if demo:
    a.reviews, a.errors = ROOT / "data/synthetic_reviews.csv", ROOT / "data/synthetic_errors.csv"
    if a.started_control is None:
        a.started_control = a.started_flags = 36
    if a.time_margin_seconds is None:
        a.time_margin_seconds = 30.0
if a.time_margin_seconds is None or not math.isfinite(a.time_margin_seconds) or a.time_margin_seconds <= 0:
    p.error("specify a finite positive prechosen time margin for custom inputs")
starts = None if a.started_control is None else dict(control=a.started_control, flags=a.started_flags)
note = ("SYNTHETIC DATA. Invented numbers that show the output format. Not a finding." if demo else
        "User-supplied tables. Verify provenance and eligibility before interpretation.")
d = load(a.reviews, a.errors)
report = supplement(a.reviews, a.errors, d, analyze(d, a.time_margin_seconds), starts)
report["excluded_reviewers"] = {k: len(v) for k, v in report["excluded_reviewers"].items()}
print(json.dumps({"note": note, **report}, indent=1, allow_nan=False))
