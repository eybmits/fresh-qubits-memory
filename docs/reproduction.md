# Reproducing the current paper

This guide targets the manuscript in `paper/prl-source/`: on the `v2` branch, version 2 of **The Fundamental Memory Ceiling of Noisy Quantum Reservoirs** (22 December 2026, not submitted); on `main`, version 1, submitted to PRL on 19 October 2026. Start from the repository root. The submitted manuscript and archived packages are preserved; reproduction commands work in separate output directories.

## Installation

Use Python 3.11 or newer:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[paper]"
```

The `paper` extra installs NumPy, SciPy, Matplotlib, and mpmath. Matplotlib 3.11.0 is excluded because of its [confirmed TeX/PDF rendering bug](https://github.com/matplotlib/matplotlib/issues/31925), which can drop minus signs. LaTeX is only required to regenerate figures or build the paper. The historical validation-report tools have separate dependencies in `.[validation]`.

## Check numbers and simulator behavior

```bash
python scripts/reproduce_paper.py check --output-dir results/local/paper-check
```

This runs seven independent checks, four at a time, in an isolated source copy (about half a minute): the operator inequalities behind the upper bounds on random instances; the constants of the proofs and every step of the bound on the register size; the exact rate and all numbers quoted about it; the algorithmic-cooling reservoir; the noisy-gate memory with injected faults; the reservoir simulator; and the statements about standard reservoirs, the washout, and the cooling reservoir. They test stated steps of the proofs; they are not proofs. Inspect `results/local/paper-check/manifest.json` and the command logs. Quoted-number extraction reads the supplied datasets; it does not rerun their campaign.

For a small actual simulation:

```bash
python scripts/run_prl_campaign.py --smoke --output-dir results/local/paper-smoke
```

The smoke run uses the original seeded Ising and Haar configurations at `n=3`, `k=1`, `q=0.9`, with six realizations each. It writes `results_main_ising.json`, `results_main_haar.json`, their merged `results_main.json`, and `run_manifest.json` with logs and provenance. A successful smoke run establishes this bounded reproduction, not completion of the full campaign or proof of the universal bound.

## Figures and manuscript

Install a TeX distribution providing `latex`, `pdflatex`, and `bibtex`, with REVTeX 4.2, standalone, TikZ/PGF, pgf-blur, Latin Modern, Helvetica (`helvet`), and cm-super. Matplotlib's TeX rendering also requires the appropriate font and rendering tools from that distribution. The build command reports missing commands or failed steps in its logs.

```bash
python scripts/reproduce_paper.py figures --output-dir results/local/paper-figures
python scripts/reproduce_paper.py build --output-dir results/local/paper-build
```

- `figures` regenerates the five figures of the Letter and its End Matter and the six supplemental figures of version 2 from the supplied data.
- `build` regenerates all eleven figures, copies them into the staged manuscript directory, and compiles the paper there (one to two minutes).
- Figure outputs: `<output>/source/figures/fig1.pdf` through `fig5.pdf`, plus `figS1.pdf` through `figS6.pdf`. File names and figure numbers agree.
- Complete rebuilt paper: `<output>/source/memory_limits_prl.pdf`.
- Provenance and commands: `<output>/manifest.json`.

The manuscript build uses the figures from that run. It must not silently fall back to the original root-level PDFs if figure generation fails. The reference PDFs are the [version-2 PDF](../paper/memory_limits_prl_2026-12-22-v2e.pdf) and the [submitted version-1 PDF](../paper/memory_limits_prl_2026-10-19-concise.pdf); rebuilt PDFs may differ in metadata or font rendering across software environments.

The image in the main README is a rendering of Fig. 3 of version 2, and the one in the paper overview shows Fig. 4 of version 1, which the submitted snapshot preserves:

```bash
pdftoppm -singlefile -scale-to 1800 -png paper/prl-source/fig3.pdf docs/assets/memory-limit
unzip -j -d work/version-1 paper/versions/2026-10-19-submitted/canonical-source.zip fig4.pdf
pdftoppm -singlefile -scale-to 1800 -png work/version-1/fig4.pdf docs/assets/memory-scaling
```

## Calculator for the memory limit

```bash
python -m fresh_qubits_memory.bounds --q 0.9 --k 5 --eps 0.01
```

prints

```text
exact rate at large k                 10.38 bits per fresh qubit
longest memory W at this k, any size  33.7 <= log2 W <= 89.7   (k times the rate: 51.9)
information about all past inputs     at most 21.4 bits
```

- `q` is the probability that noise keeps the state of a qubit in one time step, `k` the number of qubits reinitialized per time step, and `eps` the trace distance below which two states count as equal.
- The second line gives bounds on the longest memory of any reservoir with ideal gates: Theorem S4 from above and Theorem S7, with a large register, from below. They are close to each other only at large `k`. At small `k`, the finite registers of Table S1 give better lower bounds, for example 50.7 here.
- `--n 20` adds the limit for a system of 20 qubits (Proposition S6), and `--json` prints all values as JSON.
- If other processes also remove entropy, use the total number of removed bits per time step, rounded up, as `k` in the upper bound (Supplemental Sec. IX).

## Data of the memories

The checks above recompute small cases and compare them with the supplied data. To regenerate all data of the three memories, run these scripts in a copy of `paper/prl-source/`, because they overwrite the JSON files next to them:

```bash
cd paper/prl-source/sim
python exact_rate.py           # about a second
python rep_curve.py            # error-correcting reservoir with k = 5
python exact_numbers.py        # half-lives, washout, cooling reservoir
python noisy_gates.py          # two to three minutes on eight cores
python collective_memory.py    # algorithmic-cooling reservoir, one to three minutes
```

## Full simulation campaign

```bash
python scripts/run_prl_campaign.py --output-dir results/local/paper-campaign
```

This runs the original main, cold-input, noise, and evolution-time scans and the extended history-pair validation. It retains the simulator, parameters, and random-seed scheme. The full campaign includes substantially larger density matrices and long weak-noise trajectories; runtime depends on hardware and can be much longer than the smoke run.

Use a new output path. The runner creates a fresh workspace without old result JSONs, checks each lane's exit status, validates the required configurations and realization counts, and merges only complete results. On failure, inspect the logs and rerun into a new directory. Partial outputs are not successful results.

The legacy `paper/prl-source/sim/run_all.sh` entry point delegates to the safe repository runner. Frozen source ZIPs retain the scripts that were supplied with those historical packages; use the current repository command above for new runs.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests cover reference numerical cases and reproduction-tool failure paths. The GitHub workflow also runs the current-paper checks and small campaign. Figure rebuilding and manuscript compilation are verified separately from these numerical tests.

## Historical Table-I reproduction

The dependency-free majority-refresh example was developed for the original 15 October manuscript. Its half-lives are discussed in the current Supplemental Material, but it is not the full current QRC simulation campaign.

```bash
python scripts/reproduce_table1.py --output-dir results/local/table1-replay
```

For the independent historical empirical-validation campaign and its optional dependencies, see the [archived overview](repository-history.md#historical-independent-numerical-validation). Keep generated outputs separate from the committed `results/` baselines.
