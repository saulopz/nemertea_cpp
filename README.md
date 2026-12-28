# Nemertea: Territorial Expansion-Based Algorithm for the Hamiltonian Cycle Problem

[![DOI](https://img.shields.io/badge/DOI-10.22456%2F2175--2745.154973-blue)](https://doi.org/10.22456/2175-2745.154973)
[![Published in RITA](https://img.shields.io/badge/Published%20in-RITA%20v33%20n5%20(2026)-success)](https://seer.ufrgs.br/index.php/rita/article/view/154973)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-green)](LICENSE)

Nemertea is a C++23 suite designed to solve and benchmark the **Hamiltonian Cycle Problem (HCP)**. Performance is also compared with classic approaches such as Backtracking and Warnsdorff's heuristic.

![Dodecahedron Graph with Hamiltonian Cycle](images/dodecahedron.png)

## 📄 Publication

This algorithm is described in a peer-reviewed article published under the
Diamond Open Access model in the *Revista de Informática Teórica e Aplicada*
(RITA), Institute of Informatics, UFRGS, Brazil.

- **Read the paper:** https://seer.ufrgs.br/index.php/rita/article/view/154973
- **DOI:** [10.22456/2175-2745.154973](https://doi.org/10.22456/2175-2745.154973)

### How to Cite

**ABNT**

> POPOV ZAMBIASI, S. Nemertea: A Territorial Expansion-Based Algorithm for the
> Hamiltonian Cycle Problem. **Revista de Informática Teórica e Aplicada**,
> Porto Alegre, v. 33, n. 5, p. 23–35, 2026. DOI: 10.22456/2175-2745.154973.

**BibTeX**

```bibtex
@article{popovzambiasi2026nemertea,
  author    = {Popov Zambiasi, Saulo},
  title     = {Nemertea: A Territorial Expansion-Based Algorithm for the Hamiltonian Cycle Problem},
  journal   = {Revista de Inform{\'a}tica Te{\'o}rica e Aplicada (RITA)},
  volume    = {33},
  number    = {5},
  pages     = {23--35},
  year      = {2026},
  doi       = {10.22456/2175-2745.154973},
  issn      = {2175-2745},
  publisher = {Universidade Federal do Rio Grande do Sul}
}
```

## 🧬 Algorithm Suite
This repository contains a unified environment to provide a comprehensive performance analysis:
- **Nemertea**: The proposed territorial expansion algorithm (High-performance BFS-based).
- **Backtracking**: A standard exhaustive search (Baseline).
- **Warnsdorff**: A greedy heuristic adapted for Hamiltonian paths.

## 🛠 Requirements

| Tool | Version | Notes |
| :--- | :--- | :--- |
| **CMake** | ≥ 3.21 | Build system generator |
| **C++ Compiler** | C++23 | GCC 13+, Clang 15+, or MSVC 2022 |
| **Python** | 3.8+ | Required for the **benchmark suite** |
| **Git** | any | To fetch `nlohmann/json` automatically |
| **samply** | any | Optional — for CPU profiling ([install](https://github.com/mstange/samply)) |

## 📦 Prebuilt Binaries

Ready-to-use packages for Linux (x86_64), Windows (x86_64) and macOS (Apple Silicon) are available on the [Releases](https://github.com/saulopz/nemertea_cpp/releases) page. Each package keeps the repository layout (`build/bin`, `graphs`, `scripts`), so the benchmark runs directly from the extracted folder:
```bash
python3 scripts/benchmark.py 10 60
```
These binaries are built without `-march=native`, so they run on any machine of the same architecture, but they can be slightly slower. For performance measurements, build from source (see below).

## 🚀 Build Instructions

The project uses a unified CMake structure. All executables are placed in `build/bin`.

### Linux / macOS
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j$(nproc)
```

### Windows (PowerShell / CMD)
```powershell
cmake -B build
cmake --build build --config Release
```


### Native vs. portable builds
By default, with GCC or Clang (typically on Linux), the binaries are optimized for the CPU of the machine that compiles them (`-march=native`); this flag is not applied with Apple Clang or MSVC. This is the configuration used for the benchmarks in the article, and it is the recommended one for performance measurements. To build binaries that run on other machines, turn it off:
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -DNATIVE_OPTIMIZATION=OFF
```

## ✅ Tests

After building, run:
```bash
ctest --test-dir build --output-on-failure
```
On Windows, add `-C Release`. The tests require Python 3 and check that:
- every benchmark graph matches its known properties (vertices, edges, degrees and girth);
- every Hamiltonian cycle reported by a solver is valid;
- no solver reports a cycle in a non-Hamiltonian graph;
- Nemertea loads graphs whose vertex ids are not `0..n-1`.

They also run automatically on Linux, Windows and macOS for every push (GitHub Actions).

## 📊 Benchmarking

We provide a specialized Python script to execute multiple runs, handle timeouts, and calculate performance metrics (Median, Min, Max) across different graphs.

### Running the Benchmark
From the root directory:
```bash
python3 scripts/benchmark.py <runs> <timeout_in_seconds>
```
*Example: `python3 scripts/benchmark.py 10 60`*

### Results
- **Terminal**: Real-time progress with status (`FOUND`, `NOT_FOUND`, `TIMEOUT`, `INCONCLUSIVE`).
- **CSV**: Detailed logs saved in `results/benchmark_TIMESTAMP.csv`.
- **DOT**: Generated cycles are saved in `results/dot_TIMESTAMP/` for visualization.

## 🔬 Profiling

CPU profiling via [samply](https://github.com/mstange/samply), which records stack samples and opens them in the [Firefox Profiler](https://profiler.firefox.com/) for interactive flame graphs and call trees. Works on **macOS, Linux, and Windows**.

### Prerequisites

Install **samply** from [github.com/mstange/samply](https://github.com/mstange/samply):

```bash
# macOS (Homebrew)
brew install samply

# Linux / macOS (via Cargo — requires Rust toolchain)
cargo install --locked samply

# Windows (PowerShell)
powershell -c "irm https://github.com/mstange/samply/releases/download/samply-v0.13.1/samply-installer.ps1 | iex"
```

On **Linux**, you may also need to allow unprivileged perf events:
```bash
echo 1 | sudo tee /proc/sys/kernel/perf_event_paranoid
```

### Running the Profiler

```bash
make profile <algo> <graph>
```

This builds with profiling flags, records a CPU profile, and opens it in Firefox.

**Examples:**
```bash
make profile nemertea frucht
make profile backtracking att48_tsp
make profile warnsdorff petersen
```

Press **Ctrl+C** to stop the symbol server when done.

### What to Look For
- **Call Tree**: See which functions consume the most CPU time
- **Flame Graph**: Visualize the full call stack depth and width

## 📂 Input & Data Format

The suite accepts graphs in JSON format (compatible with [Grafuria](https://codeberg.org/saulopz/grafuria)).

```json
{
  "bidirectional": true,
  "vertex": [
    { "name": "A", "id": 0, "x": 0, "y": 0 },
    { "name": "B", "id": 1, "x": 10, "y": 10 }
  ],
  "edge": [
    { "id": 0, "a": 0, "b": 1, "weight": 1.0 }
  ]
}
```

## 🧪 Manual Execution
If you wish to run a single test manually:
```bash
# Nemertea
./build/bin/nemertea --graph graphs/03_hypercube4d.json --depth 7

# Nemertea, exploring neighbors in a different order on each run
./build/bin/nemertea --graph graphs/03_hypercube4d.json --depth 7 --shuffle

# Backtracking / Warnsdorff
./build/bin/backtracking graphs/03_hypercube4d.json output.dot 60
```

By default, Nemertea examines neighbors in the order in which the edges appear in the file, so its only random choice is the starting vertex. With `--shuffle`, the edge order is randomized on load, and each run also explores neighbors in a different order. This matters in graphs where some orders are unfavorable: on `hoffman-singleton`, Nemertea finds no cycle with the file order (0 of 10,000 runs), but about 0.7% of runs succeed with `--shuffle`. The results reported in the article use the default (file order).

The default search depth is 7, the value used in the article (`scripts/benchmark.py`). Up to v1.2.0 the default was 5: with it, Nemertea cannot close its first region in graphs whose shortest cycle has more than 5 edges, such as `desargues` (girth 6), so runs without `--depth 7` did not reproduce the article.

## Example Graphs

![RNET-58 Graph with Hamiltonian Cycle](images/rnet-58.png)


## 📈 Performance Results

The performance of **Nemertea** was evaluated against standard Backtracking and Warnsdorff's heuristic. The results below reflect the empirical data from `benchmark_20260401_132430.csv`, except for the rows marked with †, which come from `benchmark_20261130_121719.csv` (see *Data Corrections* below).

### 🖥️ Execution Environment
To ensure scientific integrity and reproducibility, all benchmarks were executed in a controlled *sovereign computing environment*:
* **OS:** Kubuntu 25.10 (Questing Quokka) x86_64
* **Kernel:** Linux 6.17.0-20-generic
* **Processor:** 11th Gen Intel(R) Core(TM) i7-11800H (16) @ 4.60 GHz
* **Memory:** 30.62 GiB

### 📈 Selected Results (Comparative Analysis)
The table below shows representative cases from the benchmark, including instances where traditional methods fail and one where Nemertea fails (*hoffman-singleton*):

| Graph Instance        | Vertices | Backtracking (med) | Warnsdorff (med) | **Nemertea (med)** |
| :---                  | :---:    | :---:              | :---:            | :---:              |
| **hoffman-singleton** | 50       | 30.0 $\mu s$ †     | 24.0 $\mu s$ †   | *NOT FOUND* (0/100) †  |
| **watkins-snark**     | 50       | *TIMEOUT* †        | 93.0 $\mu s$ †   | **4.0 $\mu s$** †  |
| **graph1001_hcp**     | 9,528    | *TIMEOUT*          | 57,446.5 $\mu s$ | **85.5 $\mu s$**   |
| **att48_tsp**         | 48       | 156.0 $\mu s$      | 141.0 $\mu s$    | **22.0 $\mu s$**   |
| **berlin52_tsp**      | 52       | 323.0 $\mu s$      | 374.5 $\mu s$    | **25.0 $\mu s$**   |
| **rnet-58**           | 58       | *TIMEOUT*          | 219.0 $\mu s$    | **10.0 $\mu s$**   |

*Note: `graph1001_hcp` belongs to the FHCP Challenge Set, whose instances are all known to be Hamiltonian. None of the three algorithms found the cycle: Backtracking timed out, and Warnsdorff and Nemertea terminated without a solution, Nemertea in a fraction of Warnsdorff's time. `watkins-snark` has no Hamiltonian cycle, so no algorithm finds one.*

#### Insights from the Study:
* **Scalability:** In the `graph1001_hcp` instance (9,528 vertices), each Nemertea run terminates in **85.5 $\mu s$**, while traditional Backtracking exceeds the 1-minute **TIMEOUT** threshold. This reflects the low cost per run, not a solution: the cycle exists but was not found.
* **Practical Complexity:** Data confirms that Nemertea maintains a performance profile near $O(|V| + |E|)$ in sparse instances, avoiding the exponential growth typical of exhaustive searches.
* **Efficiency in Density:** For dense graphs (TSPLIB), Nemertea is consistently **7x to 12x faster** than the baseline. Even considering its probabilistic nature, the cumulative time for multiple runs remains orders of magnitude lower than a single backtracking session.


### 🔧 Data Corrections (November 2026)
Two input graphs used in the original benchmark were found to be incorrect and have been fixed:
* `03_hoffman-singleton.json`: the edge list described a different graph (a circulant graph with 300 edges). It now contains the actual Hoffman-Singleton graph (50 vertices, 175 edges, 7-regular, girth 5).
* `02_watkins_snark.json`: one edge was missing (74 instead of 75). It now contains the complete Watkins snark.

Rows marked with † were re-measured with the corrected graphs, using the same source code and parameters on the same hardware, under Fedora 45 (Linux 7.3.6, GCC 16.2.1). Unchanged control instances (`petersen`, `frucht`, `dodecahedron`) reproduced the original medians within 1 $\mu s$. The corresponding corrections were submitted to the RITA article before publication.

## 📜 License & Scientific Attribution

This project is licensed under the MIT License. See the LICENSE file for details.
The accompanying article is published under the Creative Commons license stated on the [article page](https://seer.ufrgs.br/index.php/rita/article/view/154973). A copy of the published PDF is included in [`paper/`](paper/), covered by that article license, not the MIT License.

Scientific Integrity & Intellectual Property:

- **Algorithm Registration:** The Nemertea algorithm and its implementation are officially registered with the Brazilian National Institute of Industrial Property (INPI) under registration numbers BR512025005332-0 (v1.0) and BR512026002289-4 (v1.1).
- **Peer-Review Status:** This repository provides the source code and benchmarking suite associated with the manuscript published in *Revista de Informática Teórica e Aplicada* (RITA), v. 33, n. 5, p. 23–35, 2026 (DOI: 10.22456/2175-2745.154973).
- **Citation:** If you use this software for research purposes, please cite the associated article (see the **Publication** section at the top).

**Contact:** **Saulo Popov Zambiasi** (saulopz@gmail.com)

Professor and Researcher

## 🤖 Use of AI

*(As declared in the published article.)* Generative artificial intelligence
tools (Anthropic's Claude and Google's Gemini) were used exclusively as support
for grammatical review, refinement of academic style in the English language,
and verification of the notational consistency of the mathematical
formalization. All logical architecture, the conception of the algorithm in
C++, the design of the experiments, and the theoretical conclusions are the
full and exclusive intellectual authorship of the researcher.

After publication, the maintenance of this repository (tests, continuous integration and bug fixes, such as the uninitialized search counter and the default depth fixed in v1.2.1) also used Claude (Anthropic), with every change reviewed and tested by the author.

## Acknowledgments (GitHub Version)

I would like to thank **[Nassor Frazier-Silva](https://github.com/nassor)** for his invaluable contribution to this project, specifically for:

- Refining the `CMakeLists.txt` for macOS compatibility.
- Implementing the profiling scripts for performance and CPU consumption analysis, along with the corresponding tutorial in the `README.md`.

This collaboration was essential for ensuring the technical robustness of the implementation across different environments.