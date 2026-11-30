#!/usr/bin/env python3
"""Check that every benchmark graph is the graph its name says it is.

For each file in graphs/, compares the number of vertices and edges, the
degree set and, for small named graphs, the girth with known values.
Also checks that the file has no duplicate ids, unknown vertices,
self-loops or duplicate edges.
"""
import json
import sys
from collections import deque
from pathlib import Path

# name: (vertices, edges, degree set or None, girth or None)
EXPECTED = {
    "01_graph947_hcp":      (6598, 9898, None, None),
    "01_graph1001_hcp":     (9528, 13968, None, None),
    "02_frucht":            (12, 18, {3}, 3),
    "02_petersen":          (10, 15, {3}, 5),
    "02_watkins_snark":     (50, 75, {3}, 5),
    "03_chvatal":           (12, 24, {4}, 4),
    "03_desargues":         (20, 30, {3}, 6),
    "03_dodecahedron":      (20, 30, {3}, 5),
    "03_hoffman-singleton": (50, 175, {7}, 5),
    "03_hypercube4d":       (16, 32, {4}, 4),
    "04_att48_tsp":         (48, 1128, {47}, 3),
    "04_berlin52_tsp":      (52, 1326, {51}, 3),
    "04_rnet-58":           (58, 127, None, None),
}


def girth(adj):
    best = None
    for s in adj:
        dist, parent = {s: 0}, {s: None}
        q = deque([s])
        while q:
            u = q.popleft()
            for w in adj[u]:
                if w not in dist:
                    dist[w], parent[w] = dist[u] + 1, u
                    q.append(w)
                elif parent[u] != w:
                    c = dist[u] + dist[w] + 1
                    if best is None or c < best:
                        best = c
    return best


def check(path):
    errors = []
    data = json.loads(path.read_text(encoding="utf-8"))
    ids = [v["id"] for v in data["vertex"]]
    if len(ids) != len(set(ids)):
        errors.append("duplicate vertex ids")
    adj = {i: set() for i in ids}
    for e in data["edge"]:
        a, b = e["a"], e["b"]
        if a not in adj or b not in adj:
            errors.append(f"edge {a}-{b} references an unknown vertex")
            continue
        if a == b:
            errors.append(f"self-loop at {a}")
        elif b in adj[a]:
            errors.append(f"duplicate edge {a}-{b}")
        adj[a].add(b)
        adj[b].add(a)

    exp = EXPECTED.get(path.stem)
    if exp is None:
        errors.append("no expected values registered for this graph")
        return errors
    nv, ne, degrees, g = exp
    m = sum(len(s) for s in adj.values()) // 2
    if len(adj) != nv:
        errors.append(f"vertices: {len(adj)}, expected {nv}")
    if m != ne:
        errors.append(f"edges: {m}, expected {ne}")
    if degrees is not None and {len(s) for s in adj.values()} != degrees:
        errors.append(f"degrees: {sorted({len(s) for s in adj.values()})}, expected {sorted(degrees)}")
    if g is not None and girth(adj) != g:
        errors.append(f"girth: {girth(adj)}, expected {g}")
    return errors


def main():
    graph_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "graphs"
    files = sorted(graph_dir.glob("*.json"))
    failed = 0
    for f in files:
        errors = check(f)
        print(f"{'FAIL' if errors else 'ok  '} {f.name}")
        for e in errors:
            print(f"     - {e}")
        failed += bool(errors)
    missing = set(EXPECTED) - {f.stem for f in files}
    for name in sorted(missing):
        print(f"FAIL {name}.json is missing")
    failed += len(missing)
    print(f"\n{len(files) - failed} of {len(files)} graphs ok")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
