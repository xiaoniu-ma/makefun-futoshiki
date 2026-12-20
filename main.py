#!/usr/bin/env python3
"""Futoshiki Blitz: fastest inequality grid solver (batch, stdin/stdout).

Batch input: T puzzles, each 'N K', N rows of givens, K lines
'r1 c1 r2 c2' meaning grid[r1][c1] < grid[r2][c2]. Unique solution.

Solver: candidate bitmasks per cell with fixpoint propagation --
singleton assignment (row/col elimination), inequality bound pruning
(a < b removes >= max(b) from a and <= min(a) from b, which also
propagates along inequality chains), and hidden singles per row/col --
then MRV branching on the smallest candidate set. Pure stdlib.
"""
import sys

sys.setrecursionlimit(10000)  # deep MRV search on larger grids


def solve(n, givens, ineqs):
    full = (1 << n) - 1
    # peers[i]: cells sharing a row/col with i; less[i]/greater[i]: ineq partners
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append([r * n + k for k in range(n) if k != c] +
                         [k * n + c for k in range(n) if k != r])
    less = [[] for _ in range(n * n)]     # less[i]: j with i < j
    greater = [[] for _ in range(n * n)]  # greater[i]: j with j < i
    for r1, c1, r2, c2 in ineqs:
        a, b = r1 * n + c1, r2 * n + c2
        less[a].append(b)
        greater[b].append(a)
    units = ([[r * n + c for c in range(n)] for r in range(n)] +
             [[r * n + c for r in range(n)] for c in range(n)])

    cand0 = [full] * (n * n)
    for i, v in enumerate(givens):
        if v:
            cand0[i] = 1 << (v - 1)

    def propagate(cand):
        """Prune to fixpoint in place; return False on contradiction."""
        changed = True
        while changed:
            changed = False
            for i in range(n * n):
                m = cand[i]
                if m == 0:
                    return False
                if m & (m - 1) == 0:  # singleton: eliminate from peers
                    for p in peers[i]:
                        if cand[p] & m:
                            if cand[p] == m:
                                return False
                            cand[p] &= ~m
                            changed = True
                # inequality bounds: i < j  =>  i <= max(j)-1, j >= min(i)+1
                for j in less[i]:
                    mj = cand[j]
                    if mj == 0:
                        return False
                    hi = mj.bit_length() - 1          # max value bit of j
                    allowed = (1 << hi) - 1           # values < max(j)
                    if cand[i] & ~allowed:
                        cand[i] &= allowed
                        if cand[i] == 0:
                            return False
                        changed = True
                    lo = (cand[i] & -cand[i]).bit_length() - 1  # min bit of i
                    allowed_j = full ^ ((1 << (lo + 1)) - 1)   # values > min(i)
                    if cand[j] & ~allowed_j:
                        cand[j] &= allowed_j
                        if cand[j] == 0:
                            return False
                        changed = True
            # hidden singles: a value with one home in a unit goes there
            for unit in units:
                for v in range(n):
                    bit = 1 << v
                    home = -1
                    count = 0
                    for i in unit:
                        if cand[i] & bit:
                            count += 1
                            home = i
                            if count > 1:
                                break
                    if count == 0:
                        return False
                    if count == 1 and cand[home] != bit:
                        cand[home] = bit
                        changed = True
        return True

    def search(cand):
        if not propagate(cand):
            return None
        # MRV: branch on the unsolved cell with fewest candidates
        best, best_count = -1, n + 1
        for i in range(n * n):
            cnt = bin(cand[i]).count('1')
            if 1 < cnt < best_count:
                best, best_count = i, cnt
                if cnt == 2:
                    break
        if best == -1:
            return cand
        m = cand[best]
        while m:
            bit = m & -m
            m ^= bit
            nxt = cand[:]
            nxt[best] = bit
            solved = search(nxt)
            if solved is not None:
                return solved
        return None

    solved = search(cand0)
    return [c.bit_length() for c in solved]


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    it = iter(data)
    t = next(it, 0)
    out_lines = []
    for _ in range(t):
        n = next(it); k = next(it)
        givens = [next(it) for _ in range(n * n)]
        ineqs = [(next(it), next(it), next(it), next(it)) for _ in range(k)]
        grid = solve(n, givens, ineqs)
        for r in range(n):
            out_lines.append(' '.join(map(str, grid[r * n:(r + 1) * n])))
    sys.stdout.write('\n'.join(out_lines) + ('\n' if out_lines else ''))


if __name__ == '__main__':
    main()
