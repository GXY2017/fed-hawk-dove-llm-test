# -*- coding: utf-8 -*-
"""Speaker -> lean -> meeting probability. Reproduces lean_meetings.csv from lean_reads.csv and voters.csv.

  python aggregate.py

lean_reads.csv   one row per document: the expected cumulative number of 25bp moves the speaker would favour by the end of
                 each of the next three FOMC meetings (e1, e2, e3; hikes +, cuts -), read by an LLM under rubric/lean_v1.md
voters.csv       who voted at each meeting (FOMC statements) or is expected to vote (roster and rotation)

Per meeting M (the first meeting after the documents):
  member's lean      mean of the member's reads in the period before M (documents marked not relevant carry no view)
  mean lean          mean of e1 over the voters of M who have a read: the favoured share of one 25bp hike at M
  majority           P(more than half of the voters of M favour a hike), each voter an independent yes with probability
                     clip(e1, 0, 1); voters without a read get the mean of the others
  increments         mean of e2 - e1 over the voters of the meeting after M, and of e3 - e2 over the voters of the third
Standard library only.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def majority(ps):
    dist = [1.0]
    for p in ps:
        dist = [(dist[k] if k < len(dist) else 0.0) * (1 - p) + (dist[k - 1] * p if k else 0.0) for k in range(len(dist) + 1)]
    return sum(dist[len(ps) // 2 + 1:])


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    voters = defaultdict(list)
    for r in csv.DictReader(open(HERE / "voters.csv", encoding="utf-8-sig")):
        voters[r["meeting"]].append(r["member"])
    meetings = sorted(voters)
    by = defaultdict(lambda: defaultdict(list))
    n_docs = defaultdict(int)
    for r in csv.DictReader(open(HERE / "lean_reads.csv", encoding="utf-8-sig")):
        n_docs[r["next_meeting"]] += 1
        if r["not_relevant"] == "0":
            by[r["next_meeting"]][r["speaker"]].append((float(r["e1"]), float(r["e2"]), float(r["e3"])))
    print("meeting     documents  voters_with_a_view  mean_lean  majority  increment_2nd  increment_3rd")
    for m in sorted(by):
        avg = {s: [mean([v[k] for v in vs]) for k in range(3)] for s, vs in by[m].items()}
        i = meetings.index(m)
        have = [s for s in voters[m] if s in avg]
        yes = [min(max(avg[s][0], 0.0), 1.0) for s in have]
        maj = majority(yes + [mean(yes)] * (len(voters[m]) - len(have)))
        inc = []
        for k in (1, 2):
            later = voters[meetings[i + k]] if i + k < len(meetings) else []
            inc.append(mean([avg[s][k] - avg[s][k - 1] for s in later if s in avg]))
        print(f"{m}  {n_docs[m]:9d}  {len(have):>9d}/{len(voters[m]):<8d}  {mean([avg[s][0] for s in have]):9.3f}  {maj:8.3f}  {inc[0]:13.3f}  {inc[1]:13.3f}")


if __name__ == "__main__":
    main()
