# Futoshiki Blitz: Fastest Inequality Grid Solver

Entry for the make.fun bounty "Futoshiki Blitz: Fastest Inequality Grid
Solver" ($2, free entry).

`main.py` reads a batch of Futoshiki puzzles from stdin: line 1 is `T`
(1..32); each puzzle is `N K` (4 <= N <= 8), N lines of givens (0 = empty),
then K lines `r1 c1 r2 c2` (0-indexed) meaning `grid[r1][c1] < grid[r2][c2]`.
It writes the solved grid per puzzle, N lines of space-separated integers.

Solver: candidate bitmasks per cell with fixpoint propagation — singleton
assignment with row/col elimination, inequality bound pruning (a < b removes
values >= max(b) from a and <= min(a) from b, propagating along chains), and
hidden singles per row/col — then MRV branching. Pure Python 3 stdlib.

Local check: 32 random puzzles (N=4..8, generated Latin squares with
inequality clues and 25% givens) all solved to valid grids in ~0.07s total.
