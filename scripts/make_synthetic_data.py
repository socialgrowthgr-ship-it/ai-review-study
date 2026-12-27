"""Write an invented dataset in the real file format to data/synthetic_*.csv."""
import csv

from _path import ROOT
from study.data import synthetic_tables
from study.simulate import World

# extra_seconds is a shift of the median. The mean shift is about 23 seconds.
world = World(miss_flagged=0.20, miss_blind_spot=0.65, introduced_flags=0.15, extra_seconds=20)
for name, rows in zip(("reviews", "errors"), synthetic_tables(world, 72, 7)):
    with open(ROOT / f"data/synthetic_{name}.csv", "w", newline="", encoding="utf-8") as fh:
        out = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
