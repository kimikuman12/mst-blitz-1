# Minimum Spanning Tree Blitz — fastest exact solver

[![make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/kimikuman12/mst-blitz-1/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/kimikuman12/mst-blitz-1/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact minimum spanning tree total weight for one undirected weighted graph
(1–50,000 vertices, 0–100,000 edges, weights 0 to 2^62 − 1), or `-1` when
the graph is disconnected. Ranked by least CPU time among entries that pass
every hidden test, so the design is all constant factors:

- **Parsing is the bottleneck**, so large inputs are turned into a JSON
  array in one C-level `bytes.translate` pass (separators → commas) and
  converted by the stdlib JSON C scanner, which keeps arbitrary-precision
  integers exact — weights near 2^62 and totals past 2^63 never touch a
  float. Small inputs use `map(int, data.split())` and skip the import.
- **Packed-integer Kruskal**: each edge becomes one int,
  `(w << 32) | (u << 16) | v` (endpoints fit in 16 bits), so the built-in
  sort orders by weight with no tuple comparisons. Self-loops are dropped
  before sorting; the scan stops as soon as the tree is complete.
- **Two component engines**: union-find with path halving and union by
  size for sparse graphs; small-to-large component labels (two list
  lookups per rejected edge) when the graph is dense (`m > 6n`), where
  most scanned edges are rejected.
- Exactness first: disconnected graphs (including an isolated vertex),
  repeated edges, equal weights, zero weights and giant weights all
  return the exact total or `-1`.

Verified against all 7 public examples (including the 17,600-vertex /
50,600-edge practice test) and against a reference Kruskal on hundreds of
randomized graphs (disconnected, multi-edges, self-loops, weights up to
2^62 − 1, single vertex).

## Run

Grading protocol: reads the only file in `/input` (`<id>.in`) and writes
the answer to `/output/<id>.out`.

```sh
python3 main.py
```

For local testing, pass explicit paths instead:

```sh
python3 main.py input.in output.out
```

Input format: first line `n m`, then `m` lines `u v w` (0-based endpoints).
Output: one line, the exact MST total weight, or `-1` if disconnected.
Python 3.13, standard library only.
