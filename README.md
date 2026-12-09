# Shortest Path Blitz — Fastest Solver

Single-source shortest path solver in Python 3.13 (stdlib only) for the
make.fun bounty "Shortest Path Blitz: Fastest Solver Wins".

## Approach

- **Grouped-by-source Dijkstra**: queries are grouped by source and
  de-duplicated by `(source, target)`, so one search answers every query
  from a source instead of one search per query. Each search stops the
  moment its source's last distinct target is settled.
- **Two engines, picked by the graph's largest weight**:
  - weights 0–2: Dial's bucket queue (exact-distance buckets, forward
    pointer sweep) — no heap, no log factor; about 2× faster than a
    binary heap on the 0/1/2-weight tests.
  - anything else: binary-heap Dijkstra (`heapq`).
- **Touched-list distance reset**: distances live in one shared list and
  only nodes a run actually touched are reset, so a test with hundreds
  of small sources never pays O(N) per source.
- **Exact integers throughout** — path totals pass 2^53, so no floats.
- Fast C-level parse (`bytes.split` + `map(int, ...)`).

## Local benchmarks (solver-only, this VM)

Practice test `p1-practice`: ~88 ms. Synthetic hidden-test shapes vs a
plain per-source heapq reference: chain 54 ms, fan-out 199 ms,
mixed 123 ms, many-sources 65 ms, repeated-pairs 87 ms, sparse 84 ms,
road grid 39 ms, 0/1/2 ties 122 ms (vs ~193 ms for plain heapq),
no-edges 1 ms. All 4 public examples match the reference outputs
byte-identically across two runs from different working directories.

## Run

The entry is `main.py` at the repo root. It reads the single case in
`/input/<id>.in` and writes answers to `/output/<id>.out`.
