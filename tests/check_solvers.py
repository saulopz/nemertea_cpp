#!/usr/bin/env python3
"""Run the solvers on small graphs and check their answers.

Usage: check_solvers.py <nemertea> <backtracking> <warnsdorff> [graphs_dir]

- A reported Hamiltonian cycle must be valid: it is read from the DOT
  output and checked against the input graph.
- No solver may report a cycle in a graph that has none.
- The exact solver (Backtracking) must find a cycle when one exists.
- Nemertea must load graphs whose vertex ids are not 0..n-1.
- With --shuffle, every reported cycle must still be valid, and Nemertea
  must solve hoffman-singleton (about 0.7% of runs) within 3000 runs.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EDGE_RE = re.compile(r'V(\d+) -- V(\d+) \[color="black"')

HAMILTONIAN = ["02_frucht", "03_dodecahedron", "03_hypercube4d", "03_desargues"]
NON_HAMILTONIAN = ["02_petersen"]
NEMERTEA_RUNS = 20
failures = []


def fail(msg):
    print(f"FAIL {msg}")
    failures.append(msg)


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    order = [v["id"] for v in data["vertex"]]
    edges = {frozenset((e["a"], e["b"])) for e in data["edge"]}
    return order, edges


def is_hamiltonian_cycle(cycle_edges, order, edges):
    n = len(order)
    if len(cycle_edges) != n:
        return False
    adj = {v: [] for v in order}
    for a, b in cycle_edges:
        if frozenset((a, b)) not in edges:
            return False
        adj[a].append(b)
        adj[b].append(a)
    if any(len(adj[v]) != 2 for v in order):
        return False
    seen, prev, cur = {order[0]}, None, order[0]
    while True:
        nxt = adj[cur][0] if adj[cur][0] != prev else adj[cur][1]
        if nxt == order[0]:
            break
        seen.add(nxt)
        prev, cur = cur, nxt
    return len(seen) == n


def black_edges(dot_path, to_file_id=None):
    text = Path(dot_path).read_text(encoding="utf-8")
    pairs = [(int(a), int(b)) for a, b in EDGE_RE.findall(text)]
    if to_file_id:
        pairs = [(to_file_id[a], to_file_id[b]) for a, b in pairs]
    return pairs


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120).stdout


def check_nemertea(exe, graph, tmp, hamiltonian, extra_args=(), runs=NEMERTEA_RUNS,
                   need_solution=False):
    """Run Nemertea `runs` times and validate every reported cycle.

    With need_solution=True, stop at the first solution and fail if none
    is found within `runs` runs.
    """
    work = Path(tmp) / graph.name
    if graph.resolve() != work.resolve():
        shutil.copy(graph, work)        # Nemertea writes the .dot next to the input
    order, edges = load(work)
    label = " ".join(["nemertea", *extra_args])
    solved = done = 0
    for _ in range(runs):
        out = run([exe, "--graph", str(work), "--depth", "7", *extra_args])
        done += 1
        if "=> SOLVED" in out:
            solved += 1
            # Nemertea numbers vertices by their position in the file
            cycle = black_edges(work.with_suffix(".dot"), to_file_id=dict(enumerate(order)))
            if not is_hamiltonian_cycle(cycle, order, edges):
                fail(f"{label} reported an invalid cycle on {graph.name}")
                return
            if need_solution:
                break
        elif "INCONCLUSIVE" not in out:
            fail(f"{label} gave an unexpected output on {graph.name}: {out.strip()[:80]}")
            return
    if not hamiltonian and solved:
        fail(f"{label} reported a cycle on non-Hamiltonian {graph.name}")
    if need_solution and not solved:
        fail(f"{label} found no cycle on {graph.name} in {runs} runs")
    print(f"ok   {label:22} {graph.name}: solved {solved}/{done}")


def check_baseline(name, exe, graph, tmp, hamiltonian, exact):
    dot = Path(tmp) / f"{name}_{graph.stem}.dot"
    args = [exe, str(graph), str(dot)] + (["60"] if name == "backtracking" else [])
    out = run(args)
    order, edges = load(graph)
    found = "FOUND" in out and "No Hamiltonian" not in out
    if found:
        if not hamiltonian:
            fail(f"{name} reported a cycle on non-Hamiltonian {graph.name}")
        elif not is_hamiltonian_cycle(black_edges(dot), order, edges):
            fail(f"{name} reported an invalid cycle on {graph.name}")
    elif exact and hamiltonian:
        fail(f"{name} did not find the cycle on {graph.name}")
    print(f"ok   {name:22} {graph.name}: {'found' if found else 'not found'}")


def make_gapped_copy(src, dst):
    """Copy of a graph with ids 7, 10, 13, ... in reverse order."""
    data = json.loads(Path(src).read_text(encoding="utf-8"))
    new_id = {v["id"]: v["id"] * 3 + 7 for v in data["vertex"]}
    for v in data["vertex"]:
        v["id"] = new_id[v["id"]]
    for e in data["edge"]:
        e["a"], e["b"] = new_id[e["a"]], new_id[e["b"]]
    data["vertex"].reverse()
    Path(dst).write_text(json.dumps(data), encoding="utf-8")


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    nemertea, backtracking, warnsdorff = sys.argv[1:4]
    graph_dir = Path(sys.argv[4]) if len(sys.argv) > 4 else Path(__file__).resolve().parent.parent / "graphs"

    with tempfile.TemporaryDirectory() as tmp:
        cases = [(graph_dir / f"{g}.json", True) for g in HAMILTONIAN] + \
                [(graph_dir / f"{g}.json", False) for g in NON_HAMILTONIAN]
        for graph, ham in cases:
            check_nemertea(nemertea, graph, tmp, ham)
            check_baseline("backtracking", backtracking, graph, tmp, ham, exact=True)
            check_baseline("warnsdorff", warnsdorff, graph, tmp, ham, exact=False)

        # Nemertea with vertex ids that are not 0..n-1
        gapped = Path(tmp) / "dodecahedron_gapped_ids.json"
        make_gapped_copy(graph_dir / "03_dodecahedron.json", gapped)
        check_nemertea(nemertea, gapped, tmp, True)

        # --shuffle: cycles stay valid, and the order-sensitive case gets solved
        for graph, ham in cases:
            check_nemertea(nemertea, graph, tmp, ham, extra_args=("--shuffle",))
        check_nemertea(nemertea, graph_dir / "03_hoffman-singleton.json", tmp, True,
                       extra_args=("--shuffle",), runs=3000, need_solution=True)

    print(f"\n{'FAILED' if failures else 'all checks passed'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
