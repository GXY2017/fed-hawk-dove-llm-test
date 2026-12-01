# -*- coding: utf-8 -*-
"""Speaker -> lean -> meeting probability. Reproduces lean_meetings.csv from speaker_reads.csv and voters.csv.

  python aggregate.py

speaker_reads.csv   one row per member and meeting: an LLM read, under rubric/speaker_v1.md, of everything the member said in
                    the period before that meeting. lean_next_meeting is the share of one 25bp hike the member would favour
                    at that meeting (negative = cut); lean_second_meeting and lean_third_meeting are the further shares
                    favoured at the two meetings after it.
voters.csv          who voted at each meeting (FOMC statements) or is expected to vote (roster and rotation)

Per meeting M:
  mean lean       mean of lean_next_meeting over the voters of M who have a read
  majority        P(more than half of the voters of M favour a hike), each voter an independent yes with probability
                  clip(lean_next_meeting, 0, 1); voters without a read get the mean of the others
  second, third   mean of lean_second_meeting over the voters of the meeting after M, and of lean_third_meeting over the
                  voters of the third meeting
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
    lean, n_docs = defaultdict(dict), defaultdict(int)
    for r in csv.DictReader(open(HERE / "speaker_reads.csv", encoding="utf-8-sig")):
        n_docs[r["next_meeting"]] += int(r["documents"])
        if r["not_relevant"] == "0":
            lean[r["next_meeting"]][r["member"]] = [float(r[k]) for k in ("lean_next_meeting", "lean_second_meeting", "lean_third_meeting")]
    print("meeting     documents  voters_with_a_view  mean_lean  majority  second_meeting  third_meeting")
    for m in sorted(lean):
        v, i = lean[m], meetings.index(m)
        have = [s for s in voters[m] if s in v]
        yes = [min(max(v[s][0], 0.0), 1.0) for s in have]
        maj = majority(yes + [mean(yes)] * (len(voters[m]) - len(have)))
        later = [mean([v[s][k] for s in (voters[meetings[i + k]] if i + k < len(meetings) else []) if s in v]) for k in (1, 2)]
        print(f"{m}  {n_docs[m]:9d}  {len(have):>9d}/{len(voters[m]):<8d}  {mean([v[s][0] for s in have]):9.3f}  {maj:8.3f}  {later[0]:14.3f}  {later[1]:13.3f}")


if __name__ == "__main__":
    main()
