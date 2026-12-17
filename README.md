# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/aikogansduniaakhirat/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/aikogansduniaakhirat/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

This entry answers every maze of a test file with the length of the shortest path from `S` to `E`, or `-1` when the exit is walled off, using one breadth-first pass per maze. It is plain Python 3.13 standard library: the only import is `os`, there is no network access, and the program reads nothing outside the input directory it is handed.

The grader runs `python3 -P -s main.py` once per case. The program takes the first `*.in` file in `/input`, reads it as bytes, and writes one integer per maze, in file order, to `/output/<id>.out` with the same base name as the input. Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to read and write somewhere else; both default to the grader's paths.

Correctness was checked against an independent BFS over thousands of random and edge-shaped mazes, and the output is byte-identical on the bounty kit's twelve public and fuzz cases, well inside the 1.9 second per-case wall cap.

## How it works

- Every maze is copied once into a wall-padded flat `bytearray` of `(R + 2) * (C + 2)` bytes, with open cells as 1 and walls plus the one-cell border as 0, so no neighbour lookup ever needs a bounds check.
- The BFS uses the cell byte itself as the visited mark: clearing it on entry means each neighbour costs one `bytearray` load instead of a load plus a separate `seen` lookup.
- The four directions are unrolled in the inner loop, with `frontier` reused level by level, so the hot path allocates no tuples and calls no helpers.
- Structural fast paths answer the common easy shapes without any search: one row or one column is a straight-line check, a wall-free grid is the Manhattan distance, adjacent `S`/`E` is 1, and a start or exit with no open neighbour is `-1`.
- The 1.9 second per-case cap is never close: the worst shape, a 630x630 grid with sparse walls, answers in about a tenth of a second.
