[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/peiyuanliu212-prog/tiny-checkers-01/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/peiyuanliu212-prog/tiny-checkers-01/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

# tiny-checkers — v11.2

A deterministic 8x8 draughts engine for make.fun's
`tiny-checkers-01-run-20261201`: Python 3.13, standard library only.

`main.py` is the whole engine and the only file it reads — a
`makefun-compress/v1` stub around an LZMA stream of the source. It talks to the
env at `$MAKEFUN_ENV_URL` (`POST /game`, `POST /move`) and exits on `done`.

Compulsory captures, multi-jumps played out, crowning ends the move, no move
loses, 40 quiet plies or 400 plies draw. Evaluation, black's view: man 100, king
260, an advance table mirrored for White by the board's 180° rotation, centre
and edge terms for men, centrality for kings, and a trade term.

Search: iterative deepening 1-9 on a 48,000-node budget for the whole move (the
last unfinished iteration dropped, the previous depth's move kept), PVS, a table
kept across moves and keyed by board, side and the quiet and total ply counts,
capture-only quiescence that scores a side with no legal move as lost, two
killers a ply, history, and ordering by table move, captures, killers, history,
crowning. Mate scores are stored relative to the root. No clock, no randomness, no model call: the same position gets the same
move, so a trial replays move for move.

`main.py` is 2,726 bytes; the tree is under the 8,192-byte cap. MIT, see LICENSE.
