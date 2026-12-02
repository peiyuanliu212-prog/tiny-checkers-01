# CHANGES

Every Elo is a `grade-local --instances 7` mean over practice trials 0-6 (168
games), per-trial figures in the order the scorer printed them.

## Round 1 — first build from the spec

Written once, no exploratory variants. Move generation checked on the standard
perft counts from the opening: 7 / 49 / 302 / 1469 / 7361 / 36768 / 179740 for
depths 1-7, exact.

Then bugs, each found by a test:

- the table was keyed on the board alone though either side can be to move;
  keyed (board, side).
- its bound flag was stored inverted (fail-high kept as an upper bound).
- a man's jump directions were not filtered to forward; backward jumps were
  generated (perft depth 5 read 7482, not 7361).
- the white man's back-rank term was mirrored by file, so it never fired: rank 7
  holds files 1 3 5 7. Mirrored by the board's 180° rotation.
- the draw check came after the depth test, so a capture-only leaf on the 40-ply
  count could be scored as live.
- ordering scored crowning above killers and history; reordered as the spec lists.
- a local sort key was named `key` inside the search and shadowed the table key,
  so every entry went under one key and the table never hit (0 hits against 4739
  in the previous round's build on one position). Renamed.
- killer table 20 plies deep, short for a long chain; 64.

Cross-check: PVS + table against a plain alpha-beta with the same leaf rule, 12
positions at depths 3, 4, 5 — 0 mismatches. Local match against the previous
round's build, 24 games, both colours: 4-4-16.

**7 trials: 1186.43** (1227 1178 1135 1227 1224 1161 1153), 90% interval
1157.7 - 1215.2; 4 wins, 14.7 draws, 5.3 losses a trial; 133.6 - 168.9 s of the
360 s clock; replay matched on all 7.

Before those fixes the same 7 instances read 1015.86 (1015 986 943 1047 1053
1079 988) on 283.8 s of clock.

## Round 2 — table bounds and root window

The table narrowed the window instead of only cutting off on a proven bound, and
the root used PVS where the spec asks for the previous best move first. Local
match against round 1's build, 24 games: 5-2 (17 drawn), inside noise.

**7 trials: 1172.86** (1199 1130 1146 1182 1141 1224 1188), 90% interval
1147.4 - 1198.3. 14 points below round 1 and under the 20-point bar the brief
sets for a change worth keeping, so rolled back: the entry is round 1's build,
main.py 2,669 bytes, sha256 f3560393ef900a1a3af4216b5f2947d58770fc4712b0cf16db683f266adeaedd.

## Where it stands

1186.43 against the brief's 1,200 bar, the 90% interval straddling it. The
previous round's engine read 1192.86 and 1207.29 on the same seven instances with
other house seeds; a build's per-trial spread is about 40 points, so these means
are not separable at this sample size. Both fix rounds are spent.
