"""Read, validate and reshape the two study tables. Also writes synthetic ones."""
from __future__ import annotations

import csv
import math
import re
from collections import defaultdict

import numpy as np

from .design import (ARMS, CLEAN_DRAFTS, DRAFTS_PER_SET, ERRORS_PER_SET, MASKS, assign,
                     draft_of_error, is_flagged)

REVIEW_FIELDS = ("reviewer_id", "arm", "mask", "block", "position", "draft_id", "flags_shown",
                 "completed", "active_seconds", "decision", "introduced_errors")
ERROR_FIELDS = ("reviewer_id", "draft_id", "error_id", "missed")


def error_ids(draft_set: int):
    counter = defaultdict(int)
    out = []
    for d in draft_of_error():
        counter[d] += 1
        out.append((f"S{draft_set}-D{d + 1}", f"S{draft_set}-D{d + 1}-E{counter[d]}"))
    return out


def _read(path, fields):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if tuple(reader.fieldnames or ()) != fields:
            raise ValueError(f"{path}: columns must be {', '.join(fields)}")
        return list(reader)


def _fail(i, message):
    raise ValueError(f"line {i}: {message}")


def load(reviews_path, errors_path):
    """Return arrays for complete reviewers plus the list of excluded ones."""
    reviews = _read(reviews_path, REVIEW_FIELDS)
    marks = _read(errors_path, ERROR_FIELDS)
    people: dict[str, dict] = {}
    rows: dict[tuple, dict] = {}
    positions = set()
    for i, r in enumerate(reviews, start=2):
        if not r["reviewer_id"].strip() or not re.fullmatch(r"S[12]-D[1-8]", r["draft_id"]):
            _fail(i, "missing reviewer or invalid draft")
        pos = (r["reviewer_id"], r["block"], r["position"])
        if pos in positions or r["position"] not in {str(j + 1) for j in range(DRAFTS_PER_SET)}:
            _fail(i, "duplicate or invalid position")
        positions.add(pos)
        who = (r["arm"], r["mask"])
        if r["arm"] not in ARMS or r["mask"] not in {str(m) for m in range(MASKS)}:
            _fail(i, "unknown arm or mask")
        p = people.setdefault(r["reviewer_id"], {"who": who, "sets": {}})
        if p["who"] != who:
            _fail(i, "a reviewer cannot change arm or mask")
        if r["block"] not in ("1", "2"):
            _fail(i, "block must be 1 or 2")
        if r["flags_shown"] != str(int(r["arm"] == "flags" and r["block"] == "2")):
            _fail(i, "flags_shown does not match arm and block")
        draft_set, d = int(r["draft_id"][1]), int(r["draft_id"].split("-D")[1]) - 1
        if draft_set not in (1, 2) or not 0 <= d < DRAFTS_PER_SET:
            _fail(i, "unknown draft")
        if p["sets"].setdefault(r["block"], draft_set) != draft_set:
            _fail(i, "one block must use one draft set")
        key = (r["reviewer_id"], r["draft_id"])
        if key in rows:
            _fail(i, "duplicate reviewer and draft")
        if r["completed"] not in ("0", "1"):
            _fail(i, "completed must be 0 or 1")
        if r["completed"] == "1":
            if not math.isfinite(float(r["active_seconds"])) or not float(r["active_seconds"]) > 0:
                _fail(i, "active_seconds must be positive")
            if r["decision"] not in ("approve", "send_back"):
                _fail(i, "decision must be approve or send_back")
            if int(r["introduced_errors"]) < 0:
                _fail(i, "introduced_errors cannot be negative")
            if r["decision"] == "send_back" and int(r["introduced_errors"]):
                _fail(i, "a draft that was sent back releases no introduced errors")
        rows[key] = {**r, "d": d}
    for name, p in people.items():
        if set(p["sets"]) != {"1", "2"} or p["sets"]["1"] == p["sets"]["2"]:
            raise ValueError(f"{name}: the two blocks must use the two different draft sets")

    known = {e: (draft, k) for s in (1, 2) for k, (draft, e) in enumerate(error_ids(s))}
    missed = {}
    for i, m in enumerate(marks, start=2):
        if (m["reviewer_id"], m["draft_id"]) not in rows:
            _fail(i, "error mark without a review")
        if known.get(m["error_id"], (None,))[0] != m["draft_id"]:
            _fail(i, "error does not belong to this draft")
        if m["missed"] not in ("0", "1"):
            _fail(i, "missed must be 0 or 1")
        key = (m["reviewer_id"], m["error_id"])
        if key in missed:
            _fail(i, "duplicate error mark")
        missed[key] = int(m["missed"])

    def complete(name):
        done = [r for (who, _), r in rows.items() if who == name and r["completed"] == "1"]
        return len(done) == 2 * DRAFTS_PER_SET

    kept = [n for n in sorted(people) if complete(n)]
    out = {
        "reviewers": kept,
        "excluded": {a: [n for n in sorted(people) if n not in kept and people[n]["who"][0] == a]
                     for a in ARMS},
        "flags": np.array([people[n]["who"][0] == "flags" for n in kept]),
        "second": np.array([people[n]["sets"]["2"] for n in kept]),
        "pointed": np.array([[is_flagged(e, int(people[n]["who"][1])) for e in range(ERRORS_PER_SET)]
                             for n in kept]).reshape(len(kept), ERRORS_PER_SET),
    }
    for block in ("1", "2"):
        n = len(kept)
        b = {"missed": np.zeros((n, ERRORS_PER_SET), bool), "added": np.zeros((n, DRAFTS_PER_SET)),
             "seconds": np.zeros((n, DRAFTS_PER_SET)), "rejected": np.zeros((n, len(CLEAN_DRAFTS)), bool)}
        for i, name in enumerate(kept):
            s = people[name]["sets"][block]
            for k, (_, e) in enumerate(error_ids(s)):
                if (name, e) not in missed:
                    raise ValueError(f"{name}: no mark for error {e}")
                b["missed"][i, k] = missed[(name, e)]
            for d in range(DRAFTS_PER_SET):
                r = rows[(name, f"S{s}-D{d + 1}")]
                b["added"][i, d] = int(r["introduced_errors"])
                b["seconds"][i, d] = float(r["active_seconds"])
                if d in CLEAN_DRAFTS:
                    b["rejected"][i, CLEAN_DRAFTS.index(d)] = r["decision"] == "send_back"
        out[int(block)] = b
    return out


def synthetic_tables(world, n: int, seed: int):
    """One fake study in the real file format. For demos and tests only."""
    from .simulate import draw
    plan = assign(n, seed)
    cells, seen = [], set()
    for r in plan:
        if r["block"] == 2 and r["reviewer_id"] not in seen:
            seen.add(r["reviewer_id"])
            cells.append((r["arm"], int(r["draft_id"][1]), r["mask"]))
    d = draw(world, cells, 1, np.random.default_rng(seed))
    rng = np.random.default_rng(seed + 1)
    reviews, marks = [], []
    for r in plan:
        i, b = int(r["reviewer_id"][1:]) - 1, d[r["block"]]
        k = int(r["draft_id"].split("-D")[1]) - 1
        if k in CLEAN_DRAFTS:
            back = bool(b["rejected"][0, i, CLEAN_DRAFTS.index(k)])
        else:
            back = bool(rng.random() < 0.15)
        reviews.append({**r, "completed": 1, "active_seconds": round(float(b["seconds"][0, i, k]), 1),
                        "decision": "send_back" if back else "approve",
                        "introduced_errors": 0 if back else int(b["added"][0, i, k])})
    for i, (_, second, _) in enumerate(cells):
        for block, s in ((1, 3 - second), (2, second)):
            for e, (draft, error) in enumerate(error_ids(s)):
                marks.append({"reviewer_id": f"R{i + 1:03d}", "draft_id": draft, "error_id": error,
                              "missed": int(d[block]["missed"][0, i, e])})
    return [{f: r[f] for f in REVIEW_FIELDS} for r in reviews], marks

