"""Analyse two CSV files and print JSON. Uses the synthetic data unless told otherwise."""
import argparse
import json

from _path import ROOT
from study.analyze import analyze
from study.data import load

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--reviews", default=ROOT / "data/synthetic_reviews.csv")
p.add_argument("--errors", default=ROOT / "data/synthetic_errors.csv")
p.add_argument("--time-margin-seconds", type=float, default=30.0)
a = p.parse_args()
synthetic = "synthetic" in str(a.reviews)
note = "SYNTHETIC DATA. Invented numbers that show the output format. Not a finding." if synthetic else ""
print(json.dumps({"note": note, **analyze(load(a.reviews, a.errors), a.time_margin_seconds)}, indent=1))
