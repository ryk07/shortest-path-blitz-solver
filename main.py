"""Shortest-path solver: grouped-by-source Dijkstra over a sparse graph.

Reads the single case in /input, writes one answer per query to /output.
Python 3.13, standard library only. Exact integer arithmetic throughout
(weights reach 1e12 and path totals pass 2**53, so no floats anywhere).

Design, in brief:
  * One fast C-level parse of the whole input (bytes.split + map(int, ...)).
  * Queries grouped by source and de-duplicated by (source, target):
    one search per distinct source instead of one per query, and repeated
    pairs are answered from the same settled distance.
  * Each search stops the moment its source's last distinct target is
    settled -- it never searches past the last answer it owes.
  * Distances live in one shared list; only nodes actually touched by a
    run are reset afterwards, so a test with hundreds of small sources
    never pays O(N) per source.
  * Two search engines, picked by the graph's largest weight:
      - weights 0..2: Dial's bucket queue (exact-distance buckets in a
        dict, pointer sweeping forward). No heap, no log factor; on the
        0/1/2-weight tests this runs roughly twice as fast as a binary
        heap, and any simple-path distance is at most 2*(N-1), so the
        sweep is bounded.
      - anything else: a binary heap (heapq), the standard Dijkstra.
    A node is only ever pushed on a strict improvement, so no node is
    settled twice and no target is counted twice.
"""

import os
from heapq import heappop, heappush

INF = 1 << 62


def main():
    name = os.listdir("/input")[0]
    with open(os.path.join("/input", name), "rb") as fh:
        raw = fh.read()
    nums = list(map(int, raw.split()))
    n, m, q = nums[0], nums[1], nums[2]

    ans = [-1] * q

    # ---- adjacency as lists of (neighbour, weight) + largest weight ----
    adj = [[] for _ in range(n)]
    p = 3
    wmax = 0
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        if w > wmax:
            wmax = w
        adj[u].append((v, w))

    # ---- group queries by source; de-duplicate identical pairs ----
    # by_src: source -> {target: [query indices]}
    by_src = {}
    for qi in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        if s == t:
            ans[qi] = 0
            continue
        tgt = by_src.get(s)
        if tgt is None:
            by_src[s] = {t: [qi]}
        else:
            lst = tgt.get(t)
            if lst is None:
                tgt[t] = [qi]
            else:
                lst.append(qi)

    dist = [INF] * n
    touched = []

    if m and wmax <= 2:
        # ---- Dial's algorithm: buckets keyed by exact distance ----
        maxd = wmax * (n - 1)
        for s, targets in by_src.items():
            remaining = len(targets)
            dist[s] = 0
            touched.append(s)
            buckets = {0: [s]}
            cur = 0
            tpop = targets.pop
            while True:
                if not buckets:
                    break  # nothing left reachable; skip sweeping to maxd
                while cur <= maxd and cur not in buckets:
                    cur += 1
                if cur > maxd:
                    break
                bk = buckets[cur]
                u = bk.pop()
                if not bk:
                    del buckets[cur]
                if dist[u] != cur:
                    continue
                dist[u] = -1  # settled: stale entries skip, never re-relaxed
                idxs = tpop(u, None)
                if idxs is not None:
                    for qi in idxs:
                        ans[qi] = cur
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = cur + w
                    if nd < dist[v]:
                        if dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        lst = buckets.get(nd)
                        if lst is None:
                            buckets[nd] = [v]
                        else:
                            lst.append(v)
            for v in touched:
                dist[v] = INF
            del touched[:]
    else:
        # ---- binary-heap Dijkstra ----
        push = heappush
        pop = heappop
        for s, targets in by_src.items():
            remaining = len(targets)
            dist[s] = 0
            touched.append(s)
            heap = [(0, s)]
            tget = targets.get
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                idxs = tget(u)
                if idxs is not None:
                    for qi in idxs:
                        ans[qi] = d
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        if dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        push(heap, (nd, v))
            for v in touched:
                dist[v] = INF
            del touched[:]

    # ---- write answers in the input's query order ----
    os.makedirs("/output", exist_ok=True)
    out_name = name.rsplit(".", 1)[0] + ".out"
    with open(os.path.join("/output", out_name), "wb") as fh:
        fh.write("\n".join(map(str, ans)).encode())
        fh.write(b"\n")


if __name__ == "__main__":
    main()
