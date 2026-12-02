# CHANGES

Every Elo is a `grade-local --instances 7` mean over practice trials 0-6 (168
games); per-trial figures in the order the scorer printed them.

## v11 — first build (2026-12-02)

Written once from the spec; move generation checked on the standard perft counts
(7 / 49 / 302 / 1469 / 7361 / 36768 / 179740 for depths 1-7, exact).

First pass: **1015.86** (1015 986 943 1047 1053 1079 988), 90% interval
981.3 - 1050.5.

Bugs found by test, then fixed: the table was keyed on the board alone, its
bound flag stored inverted, a man's jumps unfiltered to forward, the white
man's back-rank term mirrored by file (so it never fired), the draw check after
the depth test, a local sort key named `key` that shadowed the table key (the
table never hit once), and a 20-ply killer table. Cross-checked against a plain
alpha-beta: 0 mismatches on 12 positions at depths 3, 4, 5.

**1186.43** (1227 1178 1135 1227 1224 1161 1153), 90% interval 1157.7 - 1215.2;
replay matched on all 7; 133.6 - 168.9 s of clock. A further change to the
table's bounds and the root window read 1172.86 and was rolled back.

## v11.2 — search correctness (2026-12-03)

Four bugs found by an external audit, each fixed alone and verified on perft 1-7,
on its own counterexample, and in 16 paired games:

- quiescence scored a side with no legal move as an ordinary position (-334
  where a loss is -100000); `mobile()` now separates the two.
- the table key left out the quiet and total ply counts, so a position already
  drawn by the 40-ply count could return a live score (322 where the answer is 0).
- mate scores were stored and read without the ply offset (99994 where the
  answer is 99998).
- a node at depth 0 was counted twice: the 48,000 budget covered about half the
  work it named.

Merged: all three counterexamples fixed, perft exact, 8-4-20 against the v11
build in 32 paired games. **7 trials: 1226.14** (1165 1298 1212 1315 1179 1227
1187), 90% interval 1183.0 - 1269.3; 7 finished, 0 timeout, 0 nondeterministic,
221.4 - 263.5 s of the 360 s clock. A first attempt at this run graded two
candidates at once and one trial replayed otherwise; alone, all seven matched.

Depth cap 16 and a 32,000-node budget were tried and dropped: they nearly double
the time a move takes, and a trial that replays otherwise is unranked.

## Where it stands

1226.14 against 1186.43 for v11, the interval straddling both. The engine is
more correct either way: four positions that used to be scored wrong are now
scored right.
