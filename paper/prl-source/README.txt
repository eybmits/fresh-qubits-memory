The Fundamental Memory Ceiling of Noisy Quantum Reservoirs -- source files of version 2, December 22, 2026
Markus Baumann, Jonas Stein, and Claudia Linnhoff-Popien
Quantum Applications and Research Laboratory (QAR-Lab), Ludwig-Maximilians-Universitaet Muenchen
Project repository: https://github.com/eybmits/fresh-qubits-memory

Status: not submitted. The PRL submission of October 19, 2026 and arXiv:2610.26228 carry version 1. Version 2 keeps
the title, the structure, and most of the results of version 1 and replaces its scaling law by an exact rate. In the
repository, docs/manuscript-2026-12-22-v2e.md lists what changed, how it was checked, and what the authors still have to
review. Earlier versions, with their own README files, figures, and checks, are preserved under
paper/versions/ and in the git history.

Manuscript (REVTeX 4.2, prl option): one file with the Letter, its End Matter, and the Supplemental Material
  pdflatex memory_limits_prl && bibtex memory_limits_prl && pdflatex memory_limits_prl && pdflatex memory_limits_prl
  memory_limits_prl.bbl is included for submission systems that do not run BibTeX.
  For a submission, the Letter with the End Matter is the file up to the comment "SUPPLEMENTAL MATERIAL"; the Supplemental
  Material (pages S1, S2, ...) is uploaded as its own PDF. It cites the reference list of the Letter, which also contains
  the references cited only in the Supplemental Material, through the note of the Supplemental-Material reference.
  Length of the Letter:  python3 checks/aps_wordcount.py memory_limits_prl.tex . /tmp/memory-limits-wordcount
  (local estimate with the method of the APS length guide, limit 3750 words; the End Matter does not count and may fill
  up to two pages; not an editorial decision)

One command from the repository root checks all numbers, or rebuilds all figures and the paper in a separate folder:
  python scripts/reproduce_paper.py check --output-dir results/local/paper-check
  python scripts/reproduce_paper.py build --output-dir results/local/paper-build

Figures (final PDFs in this folder, sources in figures/; run the commands inside figures/)
  Fig. 1       fig1.pdf        pdflatex fig1.tex                         scope of the limit (schematic)
  Fig. 2       fig2.pdf        python3 fig2a.py && pdflatex fig2.tex     the task and the reservoir
  Fig. 3       fig3.pdf        python3 fig3.py                           the memory limit: rate and size
  Fig. 4       fig4.pdf        python3 fig4bc.py && pdflatex fig4.tex    reservoirs that attain the limit, standard ones
  Fig. 5       fig5.pdf        python3 fig5c.py && pdflatex fig5.tex     memory built from noisy gates (End Matter)
  Figs. S1-S6  figS1...S6.pdf  python3 figS.py                           error-correcting and algorithmic-cooling reservoirs,
                                                                         washout, amplitude damping, simulations, qubits reset to 0
  All figures are drawn at their printed size with 8 pt text; figures/figstyle.py and figures/tikzstyle.tex hold the
  shared style (blue = memory and lower bounds, red = noise and upper bounds, purple = input, greys = standard
  reservoirs). Matplotlib needs LaTeX with helvet and cm-super, and must not be version 3.11.0, which drops minus signs.

Numbers behind the theorems (Python 3 with numpy, scipy, mpmath); the first three scripts have a --check option
  sim/exact_rate.py         rate Lambda(q^2), explicit bounds and Table S1, size limit, information law, bound for noisy
                            gates, counterexample to a memory rate independent of k; writes exact_rate.json; --check also
                            asserts the numbers quoted in the text
  sim/collective_memory.py  algorithmic-cooling reservoir (Theorems S7 and S10): bounds p_N for finite registers, their
                            validation against the full register dynamics for N <= 17, and exact memory depths of small
                            reservoirs; writes collective_memory.json (one to three minutes)
  sim/noisy_gates.py        simulation of the memory of Theorem 2 for all register sizes with n <= 160, test of the
                            corruption rule under injected faults, constants of the proof; writes noisy_gates.json (two to
                            three minutes on 8 cores)
  sim/rep_curve.py          exact response of the error-correcting reservoir with k = 5; writes rep_curve.json
  sim/exact_numbers.py      half-lives, washout of copies, and the cooling reservoir; writes exact_numbers.json

Tests of the proofs
  checks/verify_inequalities.py  the inequalities of Supplemental Secs. II, III, VII, and IX and the strong-noise bound of
                                 Sec. VI on random instances
  checks/verify_constants.py     closed formulas, the lemmas on the algorithmic-cooling reservoir, every step of the bound on the
                                 register size (Theorem S10), and constants on parameter grids
  These are numerical checks of stated steps, not proofs.

Standard reservoirs (Supplemental Sec. X)
  sim/qrc_sim.py            density-matrix simulator and estimator of the memory depth
  sim/campaign.py           all runs: python3 campaign.py main|cold|noise [ising|haar], python3 campaign.py tau
  sim/run_all.sh            the whole campaign (use scripts/run_prl_campaign.py of the repository for new runs)
  sim/test_sim.py           test of the simulator against the exact response of the error-correcting reservoir
  sim/validate_pairs.py     test of the estimator against a much larger set of history pairs
  sim/quoted_numbers.py     prints the simulation numbers and asserts the statements of the text, including those on the
                            washout and the cooling reservoir (Secs. VIII and IX)
  Data: results_main, results_cold, results_noise, results_tau, validate_pairs (JSON). results_<mode>_ising/haar are the
  raw outputs that merge.py combines. In the code, the transverse field is called h and the evolution time tau.
