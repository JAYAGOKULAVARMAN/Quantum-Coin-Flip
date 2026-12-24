# Quantum Coin Flip & Random Bit Generator

An educational, beginner-friendly quantum computing internship project built with **IBM Qiskit**, **Streamlit**, and **Matplotlib**. Every coin flip, binary string, and dice roll is obtained by executing an actual Qiskit `QuantumCircuit` — never by a classical pseudo-random number generator (PRNG) disguised as quantum logic.

---

## Project Overview

This application demonstrates how two core quantum mechanics principles — **superposition** and **measurement** — generate unbiased random binary outcomes (`0` and `1`). It provides a polished dark-themed interactive dashboard where learners can:

- Flip a virtual quantum coin (1-qubit Hadamard circuit).
- Run batch experiments (10 to 100,000 shots) to observe the Law of Large Numbers.
- Generate 1, 4, 8, 16, and 32-bit quantum random numbers.
- Roll a mathematically fair 6-sided quantum die (3-qubit rejection sampling).
- Inspect live statistical charts, circuit diagrams, and simulation history.
- Download results as CSV or TXT files.
- Read concise beginner-friendly explanations of seven foundational quantum concepts.

## Problem Statement

Classical computers are deterministic machines; standard functions such as Python's `random.randint()` rely on mathematical algorithms (PRNGs) initialized from a seed. For learners entering quantum computing, the conceptual leap from deterministic bits to probabilistic quantum amplitudes can be difficult without hands-on experimentation. This project bridges that gap with an interactive, transparent Qiskit web application.

## Project Objectives

1. Construct genuine quantum circuits using IBM Qiskit's `QuantumCircuit` API.
2. Apply Hadamard (`H`) gates to create equal superpositions and measure qubits in the computational (`Z`) basis.
3. Implement single and multi-shot quantum coin-flip simulations.
4. Build a multi-qubit quantum random bitstring generator (1, 4, 8, 16, and 32 bits).
5. Implement a fair 6-sided quantum die using 3 qubits and unbiased rejection sampling.
6. Visualize empirical outcomes vs. theoretical probabilities with interactive charts and circuit diagrams.
7. Separate quantum simulation logic cleanly from UI code and verify behavior with automated `pytest` tests.

## Technologies Used

- **Python** (tested on Python 3.14.7)
- **IBM Qiskit** (`qiskit>=2.0.0`) — circuit construction, transpilation, `Statevector`, `BasicSimulator`, `StabilizerState`
- **Qiskit Aer** (`qiskit-aer>=0.17.0`) — high-performance C++ `AerSimulator` backend (used automatically when permitted by the host OS)
- **Streamlit** (`streamlit>=1.40.0`) — interactive web dashboard
- **Matplotlib** (`matplotlib>=3.9.0`) — dark-themed charts and quantum circuit diagrams
- **NumPy** & **Pandas** — numerical helpers, tables, and CSV export
- **PyLaTeXEnc** — enhanced Matplotlib circuit rendering
- **Pytest** — automated unit testing

> **Important Backend Note (Transparency & Windows Smart App Control)**
>
> This project prefers `qiskit_aer.AerSimulator`. However, on some Windows systems with **Smart App Control** enabled (`VerifiedAndReputablePolicyState = 1`), Windows blocks the unsigned native DLL inside `qiskit_aer` (`controller_wrappers*.pyd`).
>
> When that occurs, `quantum/backend.py` **does not fake results** — it transparently switches to IBM Qiskit's official pure-Python simulators built directly into `qiskit`:
> - `qiskit.providers.basic_provider.BasicSimulator` for circuits up to 16 qubits.
> - `qiskit.quantum_info.StabilizerState` for larger Clifford-only circuits (e.g., 32-qubit QRNG).
>
> **Important:** All execution happens via classical simulation of quantum circuits — **no real quantum hardware** is connected.

## Quantum Computing Concepts Covered

1. **Classical vs. Quantum Computing** — deterministic bits vs. probabilistic qubits.
2. **Qubit** — Dirac notation `|ψ⟩ = α|0⟩ + β|1⟩` with `|α|² + |β|² = 1`.
3. **Superposition** — equal probability amplitudes `(|0⟩ + |1⟩)/√2`.
4. **Hadamard (`H`) Gate** — transforms `|0⟩` into `|+⟩` and `|1⟩` into `|−⟩`.
5. **Quantum Measurement** — projecting a qubit onto the computational (`Z`) basis.
6. **Measurement Collapse** — irreversible collapse to `0` or `1` upon observation.
7. **Quantum Random Number Generation (QRNG)** — measuring `N` independent qubits in uniform superposition to produce an `N`-bit number.

## System Requirements

- Windows, macOS, or Linux
- Python 3.10 – 3.14 (this workspace uses **Python 3.14.7** inside `.venv`)
- ~400 MB free disk space for dependencies
- Modern web browser (Chrome, Edge, Firefox)

## Installation Instructions

1. Open a terminal inside the `QuantumCoinFlip` folder.
2. Create a virtual environment (if `.venv` does not already exist):
   ```powershell
   python -m venv .venv
   ```
3. Install dependencies into `.venv`:
   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
   *(On macOS/Linux, use `./.venv/bin/python -m pip install -r requirements.txt`.)*

## How to Run the Application

From the `QuantumCoinFlip` directory (recommended on Windows):

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Or, if `.venv` is activated in your terminal:

```powershell
streamlit run app.py
```

*(Note: Using `python -m streamlit run app.py` avoids a PowerShell wrapper quirk with `streamlit.exe` on some Windows/Python 3.14 setups.)*

The dashboard opens in your default browser at `http://localhost:8501`.

## Project Structure

```text
QuantumCoinFlip/
├── .streamlit/
│   └── config.toml          # Dark navy / deep purple Streamlit theme config
├── app.py                   # Multi-page Streamlit dashboard
├── requirements.txt         # Project dependencies
├── README.md                # Project documentation
├── .gitignore               # Git ignore rules
├── quantum/
│   ├── __init__.py          # Package exports
│   ├── backend.py           # AerSimulator loader + official Qiskit fallback
│   ├── coin_flip.py         # 1-qubit single & multi-shot coin flip logic
│   ├── random_bits.py       # 1/4/8/16/32-qubit QRNG (stabilizer for >16 qubits)
│   └── quantum_dice.py      # 3-qubit fair die via rejection sampling
├── components/
│   ├── __init__.py          # UI package exports
│   ├── charts.py            # Dark-mode Matplotlib charts & Qiskit circuit renderer
│   └── ui.py                # Custom CSS, KPI cards, virtual coin & SVG die
├── tests/
│   └── test_quantum.py      # Automated pytest suite (37 tests)
└── docs/
    ├── project_report.md    # Complete internship report draft
    └── screenshots_guide.md # Checklist for capturing submission screenshots
```

## Features

- **Home Dashboard:** Hero banner, live session KPIs, superposition math, theoretical `Statevector` probabilities, and a 1-qubit circuit preview.
- **Quantum Coin Flip:** Interactive virtual coin, single flip button, measurement bit readout, raw Qiskit counts, graphical + ASCII circuit diagrams, and multi-shot batch simulator (10, 50, 100, 500, 1000, or custom value up to 100,000).
- **Random Bit Generator:** Generates 1, 4, 8, 16, or 32-bit binary strings with decimal/hex equivalents, qubit count, active simulator method, downloadable `.txt` file, and circuit diagram.
- **Quantum Dice:** 3-qubit die producing unbiased outcomes from 1 to 6 via rejection sampling (discarding `000` and `111`), full attempt log table showing rejected states, batch roll mode, and empirical frequency chart.
- **Statistics & Export:** Cumulative KPI cards, Heads vs. Tails bar chart, Observed vs. Theoretical (50%) probability distribution chart, simulation history tabs, CSV/TXT downloads, and session reset.
- **Learn Quantum:** Seven beginner-friendly topics with analogies, equations, and live Qiskit circuit diagrams.

## Expected Output

Because outcomes are probabilistic, exact numbers vary on every run. Example outputs observed from executing the project's modules locally:

- **Single Coin Flip:** `HEADS` (`0`) with `{'0': 1}` (or `TAILS` (`1`) with `{'1': 1}`).
- **1,000-Shot Coin Flip:** `489` Heads (`48.90%`), `511` Tails (`51.10%`), difference `22`.
- **8-Bit Random Number:** `01011101` (decimal `93`, hex `0x5D`).
- **32-Bit Random Number:** `00101110110111101010101110111001` (decimal `786344889`, hex `0x2EDEABB9`, `stabilizer_state` method).
- **Quantum Dice (60 rolls):** Values strictly in `1–6` with rejected `000`/`111` states logged (`18` rejections across 60 rolls in our sample run).

## Testing Instructions

Run the automated test suite:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Latest verified result: **37 passed** in `1.49s` covering circuit creation, Hadamard gate placement, measurement presence, theoretical 50/50 probabilities, single/multi-shot coin flips, invalid input validation, random bitstring length and decimal/hex conversion, 32-bit stabilizer execution, and quantum dice rejection sampling.

## Limitations

- **Simulation vs. Real Quantum Hardware:** Circuits run on classical simulators (`AerSimulator` or Qiskit's official `BasicSimulator` / `StabilizerState`), not physical quantum processors. Simulator randomness is ultimately backed by software entropy rather than physical quantum collapse.
- **Windows Smart App Control:** On systems blocking unsigned `.pyd` extensions, `qiskit_aer`'s native C++ library cannot load, so the app uses Qiskit's pure-Python simulators.
- **In-Memory Session History:** Simulation history lives inside `st.session_state` and clears when the browser tab refreshes or the server restarts (export to CSV/TXT to save permanently).
- **No Quantum Noise Modeling:** Ideal noiseless simulation is used for educational clarity.

## Future Enhancements

- Optional integration with **IBM Quantum Platform** real QPUs using Qiskit Runtime primitives (with user-supplied API token).
- Configurable noise models (depolarizing, readout error) when running on `AerSimulator`.
- Statistical randomness tests (e.g., frequency monobit test, runs test, chi-square goodness-of-fit).
- Persistent SQLite history database across sessions.
- Bloch sphere interactive visualization for single-qubit states.

## References

1. IBM Qiskit Documentation — https://docs.quantum.ibm.com/
2. Qiskit Aer Documentation — https://qiskit.github.io/qiskit-aer/
3. Nielsen, M. A., & Chuang, I. L. (2010). *Quantum Computation and Quantum Information*. Cambridge University Press.
4. Gottesman, D. (1998). *The Heisenberg Representation of Quantum Computers* (stabilizer / Clifford simulation theorem).
5. Streamlit Documentation — https://docs.streamlit.io/
6. Matplotlib Documentation — https://matplotlib.org/
