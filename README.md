# The Fundamental Memory Ceiling of Noisy Quantum Reservoirs

**Markus Baumann, Jonas Stein, and Claudia Linnhoff-Popien · QAR-Lab, LMU Munich**

[![Scientific checks](https://github.com/eybmits/fresh-qubits-memory/actions/workflows/ci.yml/badge.svg?branch=v2)](https://github.com/eybmits/fresh-qubits-memory/actions/workflows/ci.yml?query=branch%3Av2)

[arXiv:2610.26228 (version 1)](https://arxiv.org/abs/2610.26228) · [Version 2 PDF](paper/memory_limits_prl_2026-12-22-v2i.pdf) · [Calculator](#calculator) · [Reproduce the results](docs/reproduction.md) · [Cite this work](#citation-and-license)

**How long can a noisy quantum system remember an input?** Depolarizing noise adds entropy at every time step, and fresh qubits carry it away. Without feedback or another way to remove entropy, the number `k` of fresh qubits per step therefore limits the memory, whatever the size and the dynamics of the system.

![Figure 3 of version 2: (a) the longest memory lies between two bounds that grow exponentially with the number of input qubits; (b) three reservoirs of 36, 100, and 36 qubits, of which the first two share the same limit and the third, with more input qubits, has a higher one.](docs/assets/memory-limit.png)

*Figure 3 of version 2, with q = 0.9 and ε = 0.01. (a) The longest memory lies in the hatched band and grows exponentially with the number `k` of input qubits, which are refreshed at every step; at large `k`, both bounds have the same rate. (b) Reservoirs with the same `k` share the same limit, whatever their size.*

## Main results

These are the results of version 2, for depolarizing noise that keeps the state of a qubit with probability `q` per step:

- **Exact rate.** The longest memory of one bit is 2^(kΛ) steps to leading order in the exponent, with Λ = Σⱼ q²ʲ/(1 − q²ʲ). An explicit reservoir with ideal gates attains it, and no quantum code can exceed it. [Senge](https://arxiv.org/abs/2612.01141) earlier proved the first term of this sum with the same kind of reservoir; the other terms and the matching upper bound are new.
- **Noisy gates.** At weak noise, memory can still grow exponentially with `k` when every two-qubit gate is noisy.
- **Rare refreshing.** If the qubits are refreshed only every P steps, the same law holds with q^P in place of q. At 1% noise per step and P = 100, a memory of a million steps takes at least 24 fresh qubits (ε = 0.01).
- **Noisy circuits.** With `k` resets per layer and no feedback, only the last O(log n) + 2^(kΛ) layers affect the final state, to leading order in the exponent.
- **Size.** Too few qubits also limit the memory: the full rate needs at least about 3.1`k` retained qubits at q = 0.9 and 34`k` at q = 0.99.
- **Information.** At any size, the state holds at most kq²/(1 − q²) bits about its entire past. For tasks that need many inputs at once, this can be the tighter limit.

The limit is a scaling law for large `k`, not a forecast for small devices. It does not cover feedback from a noiseless classical memory, and energy relaxation can lift it.

## Two versions

| | Version 1 | Version 2 |
|---|---|---|
| **Result** | memory grows exponentially with `k`; upper and lower exponents differ | the exact exponent, noisy gates, size and information limits |
| **Status** | submitted to Physical Review Letters on 19 October 2026; [arXiv:2610.26228](https://arxiv.org/abs/2610.26228) | finished draft, not submitted; on hold until the journal decides on version 1 |
| **Branch** | [`main`](https://github.com/eybmits/fresh-qubits-memory/tree/main) | [`v2`](https://github.com/eybmits/fresh-qubits-memory/tree/v2) (this one) |
| **Paper** | [PDF, 25 pages](paper/memory_limits_prl_2026-10-19-concise.pdf) | [PDF, 18 pages](paper/memory_limits_prl_2026-12-22-v2i.pdf) |
| **Notes** | [scope and checks](docs/manuscript-2026-10-19-submitted.md) | [changes, checks, and open items](docs/manuscript-2026-12-22-v2i.md) |

Version 2 answers two questions that version 1 left open: the gap between the exponents, and whether a quantum code can beat the classical rate.

## Installation

Python 3.11 or newer is required.

```bash
git clone --branch v2 https://github.com/eybmits/fresh-qubits-memory.git
cd fresh-qubits-memory
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[paper]"
```

## Calculator

The calculator prints the exact rate and the upper and lower bounds on the longest memory for any `q`, `k`, and accuracy `eps`. It needs only the Python standard library:

```bash
python -m fresh_qubits_memory.bounds --q 0.9 --k 5 --eps 0.01
```

Add `--n 20` for the limit set by a total of 20 qubits, or `--json` for machine-readable output. In Python, use `from fresh_qubits_memory.bounds import memory_bounds`. The [reproduction guide](docs/reproduction.md#calculator-for-the-memory-limit) explains the output.

## Reproduce the paper

```bash
# Check the numbers in the paper and the stated steps of the proofs (about half a minute).
python scripts/reproduce_paper.py check --output-dir results/local/paper-check

# Run a small simulation of standard reservoirs.
python scripts/run_prl_campaign.py --smoke --output-dir results/local/paper-smoke

# Redraw all figures and compile the paper; needs LaTeX.
python scripts/reproduce_paper.py build --output-dir results/local/paper-build
```

Every command works on a copy and writes its logs and a manifest to the output directory, so use a new directory for each run. The [reproduction guide](docs/reproduction.md) covers the LaTeX packages, the full simulation campaign, and the tests.

## What is where?

| Path | Contents |
| --- | --- |
| [paper/](paper/README.md) | Both versions of the paper, with links to PDFs, sources, and provenance |
| [paper/prl-source/](paper/prl-source/) | Editable source of version 2: LaTeX, figures, simulations, and data |
| [src/fresh_qubits_memory/bounds.py](src/fresh_qubits_memory/bounds.py) | Calculator for the memory limit |
| [scripts/](scripts/) | Commands for checks, figures, and simulations |
| [tests/](tests/) | Unit tests |
| [docs/](docs/README.md) | Reproduction guide, notes on every manuscript version, and project history |
| [results/](results/README.md) | Reference results of the first manuscript of October 2026 |
| [paper/versions/](paper/versions/) | Frozen sources and provenance of all earlier manuscripts |

## How far the evidence goes

The theorems are proved in the Supplemental Material. The programs here test individual steps of the proofs and the numbers in the text; they do not prove the theorems. The authors have not yet checked all new proofs of version 2 line by line. The [change notes](docs/manuscript-2026-12-22-v2i.md#open-items) list what is open and how AI was used.

## Citation and license

Please cite [arXiv:2610.26228](https://arxiv.org/abs/2610.26228) (DOI [10.48550/arXiv.2610.26228](https://doi.org/10.48550/arXiv.2610.26228)); [CITATION.cff](CITATION.cff) has the full entry. It describes version 1, the only version on arXiv. The paper was submitted to Physical Review Letters; this does not imply acceptance.

The software is available under the [MIT License](LICENSE). The manuscripts, figures, data, and third-party material have separate rights; see [LICENSING.md](LICENSING.md).
