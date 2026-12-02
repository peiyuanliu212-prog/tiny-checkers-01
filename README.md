# tiny-checkers — v11

A deterministic 8x8 English draughts engine for make.fun's
`tiny-checkers-01-run-20261201`: Python 3.13, standard library only.

`main.py` is the whole engine and the only file it reads — a
`makefun-compress/v1` stub around an LZMA stream of the source. It talks to the
env at `$MAKEFUN_ENV_URL` (`POST /game`, `POST /move`) and exits on `done`.

## The game

32 dark squares, `RANK = sq // 4`, `FILE = (sq % 4) * 2 + (RANK & 1)`; men `±1`,
kings `±2`. Capture compulsory, multi-jumps played out, crowning ends the move,
no move loses, 40 quiet plies or 400 plies draw.

## Evaluation, black's view

Man 100, king 260; an advance table by rank, mirrored for White by the board's
180° rotation; +3 in the centre (ranks 2-5, files 2-5), -1 on the file 0 and 7
edges, +8 on the back rank beside the centre and +4 at its middle; a king term
3 * (min(file, 7-file) + min(rank, 7-rank)) - 6; and
`int(material * (24 - pieces) / 96)` as pieces come off.

## Search

Iterative deepening 1-9 on a 48,000-node budget for the whole move (the last
unfinished iteration is dropped, the previous depth's move kept), PVS, a table
kept across moves and keyed by (board, side), capture-only quiescence that never
stands pat, two killers a ply, history, and ordering by table move, captured
value plus jumps, killers, history and crowning. One legal move is played at
once. No clock, no randomness, no model call: the same position always gets the
same move, so a trial replays move for move.

## Size

`main.py` 2,669 bytes; the tree is under the 8,192-byte cap. MIT, see LICENSE.
