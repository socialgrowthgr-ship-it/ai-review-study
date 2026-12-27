"""Print the assignment of reviewers to arm, draft set, flag mask and order as CSV."""
import argparse
import csv
import sys

import _path  # noqa: F401
from study.design import assign

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--reviewers", type=int, required=True, help="multiple of 12")
p.add_argument("--seed", type=int, required=True, help="record it before recruitment")
a = p.parse_args()
rows = assign(a.reviewers, a.seed)
out = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
out.writeheader()
out.writerows(rows)
