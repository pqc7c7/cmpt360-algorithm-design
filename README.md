# CMPT 360 Algorithm Design Project — Option 2

## Longest Cubic Subsequence (LCubS)

This project compares five exact algorithms for finding a longest cubic subsequence of an input sequence `S`. A cubic subsequence has the form `X + X + X`, where `X` may be empty. The output is the entire cubic subsequence, not just the repeated block. Different optimal outputs of the same length are acceptable.

## 1. Project files

```text
project/
├── baseline.py              # Main baseline implementation
├── fasterAlgo.py            # Main DP implementation and three improvements
├── experiment.py            # Correctness checks and performance experiments
├── plotting.py              # Generate figures from CSV results
├── README.md                # This file
├── experiment_results/      # Recorded experimental results
│   ├── results.csv
│   ├── summary.csv
│   ├── scalability.csv
│   └── settings.json
└── figures/                 # Generated PNG figures
    ├── 01_runtime.png
    ├── 02_scalability.png
    ├── 03_dp_states.png
    ├── 04_pruning.png
    ├── 05_alphabet.png
    └── 06_alphabet_pruning.png
```

The report is submitted separately as a DOCX or PDF. The code ZIP should include both main Python files, the experiment and plotting scripts, this README, and the recorded data and figures for reproducibility.

## 2. Algorithms

| Algorithm | Main idea | Worst-case time upper bound | Auxiliary space upper bound |
| --- | --- | --- | --- |
| Baseline | Enumerate candidate blocks in decreasing length and test their triple repetition with a greedy subsequence check | O(n 2^n) | O(n) |
| Standard DP | Enumerate all two-cut partitions and solve three-sequence LCS using a 3D DP table | O(n^5) | O(n^3) |
| Counter Pruned DP | Skip partitions whose character-frequency upper bound cannot improve the best block | O(n^5) | O(n^3) |
| Prefix Sum Pruned DP | Compute the same upper bounds using prefix character counts | O(n^5) | O(n^3) |
| Sorted Pruned DP | Visit partitions in decreasing upper-bound order and stop when no remaining split can improve the best block | O(n^5) | O(n^3) |

All five algorithms preserve optimality. The optimizations reduce actual work rather than the overall worst-case time upper bound. Prefix counts require O(n sigma) additional space, where sigma is the number of distinct input characters; sorted search stores O(n^2) split records.

## 3. Environment and dependencies

The recorded experiments used Python 3.13.9 (Anaconda) on Windows 11, with an Intel processor, 24 logical processors and approximately 32 GB RAM. The algorithm implementations use Python standard-library facilities. The experiment uses `psutil`; the plotting script uses `pandas` and `matplotlib`.

Extract the ZIP, open a terminal in the project directory, and run:

```bash
python --version
python -m pip install psutil pandas matplotlib
```

Exact third-party package versions were not recorded in `settings.json`. Runtime and memory measurements may vary on other systems.

## 4. Correctness checks and quick run

Run the implementation scripts directly to execute any built-in test drivers included in the submitted versions:

```bash
python baseline.py
python fasterAlgo.py
```

For an integrated smoke test of the five algorithms and the experiment pipeline, run:

```bash
python experiment.py --quick --repeats 1 --cases 1 --output quick_results
```

The quick run is not the full reported experiment. It writes to a separate directory. The experimental checks validate that successful outputs are cubic subsequences of the input and compare their lengths across successful algorithms for the same input. A timeout is not a correctness failure and provides no optimality comparison for that algorithm on that input.

Example cases for manual checking:

| Input | Optimal output example | Optimal length |
| --- | --- | ---: |
| empty string | empty string | 0 |
| `abc` | empty string | 0 |
| `aaa` | `aaa` | 3 |
| `abcabcabc` | `abcabcabc` | 9 |
| `atcgtatgcatgca` | `atgatgatg` | 9 |

The last input may also produce another optimal cubic subsequence, such as `atcatcatc`. Compare optimal lengths and output validity, not exact string equality.

## 5. Reproduce the full performance experiment

From the project root, run:

```bash
python experiment.py
```

The default full experiment uses the following recorded settings:

- Random seed: 42.
- Five input instances per group; three timing repetitions per successful instance.
- Process timeout: 10 seconds; monitored memory threshold: 512 MiB.
- Scalability: random DNA strings with alphabet size four and candidate lengths 6, 9, 12, 15, 18, 21, 24, 30, 40, 50, 75, 100, 150, 200, 300 and 500. The scalability sweep stops testing an algorithm after its first unsuccessful size group.
- Alphabet-size experiment: n = 50, alphabet sizes 2, 4, 8, 16 and 26.
- Structure experiment: n = 50, uniform random, highly repetitive, periodic and distinct-character inputs.

Algorithms are compared using shared input instances. Each successful instance is summarized by its median runtime; group runtimes are means of successful instance medians. Memory is measured separately as sampled peak process RSS, not exact algorithm-only memory. The timeout applies to the worker process, so startup and measurement overhead can affect whether a run completes.

The full experiment may take a substantial amount of time, especially because of repeated timeouts. Keep the original `experiment_results/` directory as evidence before rerunning. To save a fresh run separately:

```bash
python experiment.py --output reproduced_results
```

### Output files

| File | Contents |
| --- | --- |
| `results.csv` | Individual algorithm/input records, status, runtime, peak RSS, output length, split counts, DP calls and DP cells |
| `summary.csv` | Group-level success counts and mean performance statistics |
| `scalability.csv` | Largest tested size with all cases successful, first failed size, runtime and memory |
| `settings.json` | Experimental configuration and machine information |

A DP cell count represents the number of interior states processed by the DP calls. Pruning rate is the percentage of split pairs skipped. A size passes only if all five input instances complete successfully. Reported maximum sizes are tested limits, not absolute algorithm limits.

## 6. Generate report figures

To regenerate the six figures from the original recorded data without rerunning the experiments:

```bash
python plotting.py --input experiment_results --output figures
```

To generate figures from a new full run:

```bash
python plotting.py --input reproduced_results --output reproduced_figures
```

The plotting script checks group counts against the raw CSV records and saves six English-language PNG files at 300 DPI. Runtime plots use logarithmic vertical axes and exclude incomplete groups. The DP-state plot expects results at n = 100; if a slower machine cannot complete this group, use the supplied original data to reproduce the report figures. The quick-run data are not intended for the full plotting script.

## 7. Recorded results

The supplied original run contains 525 algorithm/input records: 465 successful and 60 timed out. Baseline passed all five cases at n = 24 and first failed at n = 30. All four DP variants passed at n = 100 and first failed at n = 150. At n = 100, Standard DP averaged 9.705 s and Sorted Pruned DP averaged 3.483 s. These are measurements from the recorded environment, not guaranteed results on every machine.

## 8. AI assistance

ChatGPT substantially assisted with algorithm design, code generation and debugging, correctness and complexity arguments, experimental scripts, data analysis, figures, and report drafting. The project combines standard algorithmic techniques with problem-specific pruning and search-order decisions developed through iteration and AI-assisted discussion. The student ran the local implementations and recorded performance experiments. The report provides further details; no claim of independent invention or research novelty is made.
