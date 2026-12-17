"""make.fun bounty: "Fastest Python 3.13 Maze Shortest-Path Solver".

The grader runs this file once per test case as
    python3 -P -s main.py
with one input file /input/<id>.in holding several grid mazes separated by a
single empty line.  For every maze we print the fewest 4-neighbour moves from S
to E, or -1 when E is walled off, one integer per line, and the ranking is the
least CPU time among the passing entries.

Why this is fast: every maze is copied once into a flat bytearray of
(R+2) * (C+2) bytes whose one-cell border and whose walls are 0 while open
cells are 1.  The border means a neighbour is just p-1, p+1, p-stride or
p+stride, so the inner loop never does a bounds check; bytes.find locates S
and E and a 256-byte translate table turns a whole row into 0/1 in C.  BFS
marks a cell visited by clearing its byte, so a neighbour costs one bytearray
load instead of a load plus a separate "seen" lookup, and the four directions
are written out unrolled so the hot loop allocates nothing and calls nothing.
"""

import os

WALL = 35  # ord("#")

# Built ONCE at import, never per maze: '#' -> 0 (wall), every other byte
# ('S', 'E', '.') -> 1 (open), so a whole row can be translated in C.
_t = bytearray(b"\x01" * 256)
_t[WALL] = 0
TABLE = bytes(_t)


def answer(block):
    """Answer one maze from its raw bytes (no blank line around it)."""
    rows = block.split(b"\n")
    R = len(rows)
    C = len(rows[0])

    # S and E may share a row, so search both markers in every row.
    sr = sc = er = ec = -1
    for r in range(R):
        row = rows[r]
        i = row.find(b"S")
        if i >= 0:
            sr = r
            sc = i
        j = row.find(b"E")
        if j >= 0:
            er = r
            ec = j
    if sr < 0 or er < 0:  # impossible under the spec, kept as a guard
        return 0

    dr = er - sr
    if dr < 0:
        dr = -dr
    dc = ec - sc
    if dc < 0:
        dc = -dc

    # ---- structural fast paths: no grid, no search ----------------------
    if R == 1:
        # one row: the only route is the straight segment between S and E
        row = rows[0]
        seg = row[sc + 1:ec] if ec > sc else row[ec + 1:sc]
        return -1 if 35 in seg else dc
    if C == 1:
        # one column: the same argument along the single column
        lo, hi = (sr, er) if er > sr else (er, sr)
        for k in range(lo + 1, hi):
            if rows[k] == b"#":
                return -1
        return dr
    if 35 not in block:
        # no wall at all: every cell is open, so Manhattan is the answer
        return dr + dc
    if dr + dc == 1:
        # S and E orthogonally adjacent: one move, whatever the walls do
        return 1
    # S or E with no open neighbour on all four sides can never be joined
    # (out of bounds counts as a wall)
    for r, c in ((sr, sc), (er, ec)):
        if r > 0 and rows[r - 1][c] != 35:
            continue
        if r + 1 < R and rows[r + 1][c] != 35:
            continue
        if c > 0 and rows[r][c - 1] != 35:
            continue
        if c + 1 < C and rows[r][c + 1] != 35:
            continue
        return -1

    stride = C + 2
    grid = bytearray((R + 2) * stride)
    for r in range(R):
        off = (r + 1) * stride + 1
        grid[off:off + C] = rows[r].translate(TABLE)
    start = (sr + 1) * stride + sc + 1
    end = (er + 1) * stride + ec + 1

    # BFS inlined: per level only one alias of nxt.append.  Each direction
    # reads g[q] once; a set byte means "open and unvisited", and clearing it
    # is the visited mark, so no separate seen structure is ever touched.
    g = grid
    g[start] = 0
    frontier = [start]
    d = 0
    while frontier:
        d += 1
        nxt = []
        ap = nxt.append
        for p in frontier:
            q = p - 1
            if g[q]:
                if q == end:
                    return d
                g[q] = 0
                ap(q)
            q = p + 1
            if g[q]:
                if q == end:
                    return d
                g[q] = 0
                ap(q)
            q = p - stride
            if g[q]:
                if q == end:
                    return d
                g[q] = 0
                ap(q)
            q = p + stride
            if g[q]:
                if q == end:
                    return d
                g[q] = 0
                ap(q)
        frontier = nxt
    return -1


def solve(data):
    out = []
    for block in data.replace(b"\r", b"").split(b"\n\n"):
        block = block.strip(b"\n\r")
        if block:
            out.append(answer(block))
    return out


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    name = None
    for n in sorted(os.listdir(ind)):
        if n.endswith(".in"):
            name = n
            break
    if name is None:
        return

    with open(ind + "/" + name, "rb") as fh:
        data = fh.read()

    answers = solve(data)
    body = ("\n".join(map(str, answers)) + "\n").encode()
    with open(outd + "/" + name[:-3] + ".out", "wb") as fh:
        fh.write(body)


if __name__ == "__main__":
    main()
