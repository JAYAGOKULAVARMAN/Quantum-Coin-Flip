# Quantum Coin Flip & Random Bit Generator — Project Report

---

## 1. Title Page Details

| Field | Details |
|-------|---------|
| **Project Title** | Quantum Coin Flip & Random Bit Generator |
| **Student Name** | `[Enter Your Full Name]` |
| **Roll Number / Student ID** | `[Enter Your ID]` |
| **Program / Department** | `[Enter Degree & Department]` |
| **Institution / University** | `[Enter Institution Name]` |
| **Internship Organization** | `[Enter Company / Lab Name]` |
| **Supervisor / Mentor** | `[Enter Mentor Name]` |
| **Submission Date** | `[Enter Date]` |
| **Technology Stack** | Python, IBM Qiskit, Qiskit Aer (with official Qiskit fallback), Streamlit, Matplotlib, NumPy, Pandas, Pytest |

---

## 2. Abstract

Random number generation underpins simulations, cryptography, sampling, and decision algorithms. Classical software generators rely on deterministic pseudo-random number generators (PRNGs), whereas quantum mechanics offers a fundamentally probabilistic model through superposition and measurement. This project implements an educational, web-based **Quantum Coin Flip & Random Bit Generator** using **IBM Qiskit** and **Streamlit**. A single-qubit Hadamard (`H`) circuit simulates a fair quantum coin flip (mapping `|0⟩` to HEADS and `|1⟩` to TAILS) for both single and multi-shot experiments (up to 100,000 shots). A multi-qubit Hadamard circuit generates 1, 4, 8, 16, and 32-bit random binary numbers, employing exact stabilizer simulation for large qubit counts so 32-qubit circuits execute instantaneously without requiring 64 GB of statevector RAM. An optional 3-qubit quantum dice simulator produces fair outcomes from 1 to 6 using unbiased rejection sampling. All simulation logic is modularized separately from the user interface and validated with 37 automated `pytest` unit tests. Results are obtained solely from classical quantum-circuit simulators (`AerSimulator` when permitted by the host OS, or Qiskit's official pure-Python `BasicSimulator` and `StabilizerState` backends when Windows Smart App Control blocks `qiskit_aer`'s unsigned native extension), not from physical quantum hardware.

---

## 3. Introduction

Classical computers store and process information using bits restricted strictly to `0` or `1`. Quantum computers operate on **qubits**, which can exist in coherent linear combinations (**superposition**) of the basis states `|0⟩` and `|1⟩`. When a qubit prepared in equal superposition is measured in the computational (`Z`) basis, Born's rule dictates that it collapses probabilistically to `0` or `1`, each with probability `0.5`.

This internship project turns that foundational quantum experiment into an accessible, interactive dashboard that beginners can explore without specialized hardware or complex setup.

---

## 4. Problem Statement

Beginners learning quantum computing often encounter abstract linear algebra before seeing how quantum gates produce observable outputs. Meanwhile, classical demonstrations that substitute `random.choice([0, 1])` fail to teach real quantum circuit construction, gate operations, transpilation, or measurement statistics. There is a clear need for a clean, modular, beginner-friendly educational tool that genuinely constructs and simulates Qiskit quantum circuits while visualizing empirical distributions and theoretical expectations side by side.

---

## 5. Objectives

- Build an interactive web application demonstrating quantum superposition and measurement.
- Construct genuine 1-qubit, 3-qubit, and N-qubit Qiskit `QuantumCircuit` objects with Hadamard gates and classical measurements.
- Support single and multi-shot coin flips (10, 50, 100, 500, 1000, and custom values).
- Generate 1, 4, 8, 16, and 32-bit random numbers with binary, decimal, and hexadecimal outputs.
- Implement a fair 6-sided quantum die using 3 qubits and rejection sampling (discarding `000` and `111`).
- Visualize results using dark-themed charts and Qiskit Matplotlib circuit diagrams, and allow CSV/TXT export.
- Provide concise educational documentation for seven core quantum computing concepts.
- Verify correctness through automated unit testing.

---

## 6. Existing System

Existing beginner approaches typically fall into two categories:
1. **Classical RNG scripts** that mimic coin flips using deterministic PRNGs (e.g., Mersenne Twister), offering no exposure to qubits, Hadamard gates, or quantum circuits.
2. **Static command-line notebooks** that print raw Qiskit dictionary counts (such as `{'0': 498, '1': 502}`) without interactive controls, multi-bit QRNG visualization, fair dice rejection sampling logs, exportable history, or beginner-oriented explanations.

---

## 7. Proposed System

The proposed system delivers a cohesive, modular **Streamlit dashboard** backed by an isolated `quantum/` simulation package. Every user action constructs and executes an authentic Qiskit `QuantumCircuit`. It transparently detects whether `qiskit_aer.AerSimulator` can load on the host OS; if Windows Smart App Control blocks `qiskit_aer`'s unsigned native DLL, the system honestly switches to IBM Qiskit's official pure-Python `BasicSimulator` (≤ 16 qubits) and `StabilizerState` (> 16 qubits) backends and reports the exact active backend inside the UI.

---

## 8. System Architecture

```text
+-------------------------------------------------------------------+
|                     Streamlit UI Layer (app.py)                   |
|  Home | Coin Flip | Random Bits | Quantum Dice | Stats | Learn    |
+------------------------------+------------------------------------+
                               |
          +--------------------+--------------------+
          |                                         |
          v                                         v
+---------------------------+        +------------------------------+
|  UI & Viz (components/)   |        |  Quantum Engine (quantum/)   |
|  - ui.py (CSS, KPI cards, |        |  - coin_flip.py (1 qubit)    |
|    virtual coin & SVG die)|        |  - random_bits.py (1..32 q)  |
|  - charts.py (Matplotlib  |        |  - quantum_dice.py (3 qubit) |
|    bar/prob + circuit mpl)|        |  - backend.py (adapter)      |
+---------------------------+        +--------------+---------------+
                                                    |
                                                    v
                                     +------------------------------+
                                     |      IBM Qiskit Backends     |
                                     |  1. AerSimulator (preferred) |
                                     |  2. BasicSimulator (<=16 q)  |
                                     |  3. StabilizerState (>16 q)  |
                                     +------------------------------+
```

---

## 9. Methodology

1. **Environment Verification:** Inspected `.venv` (Python 3.14.7) and verified wheel availability for Qiskit, Qiskit Aer, Streamlit, Matplotlib, NumPy, Pandas, PyLaTeXEnc, and Pytest.
2. **Backend Diagnostics:** Discovered that Windows Smart App Control (`VerifiedAndReputablePolicyState = 1`) blocked `qiskit_aer`'s unsigned `controller_wrappers.cp314-win_amd64.pyd` DLL. Built `quantum/backend.py` to prefer `AerSimulator` automatically while transparently falling back to official Qiskit pure-Python simulators (`BasicSimulator` and `StabilizerState`).
3. **Quantum Circuit Design:** Implemented separate, well-documented modules for 1-qubit coin flips, N-qubit random bitstrings, and 3-qubit quantum dice.
4. **Visualization & UX:** Designed a dark navy / deep purple theme (`.streamlit/config.toml` + custom CSS) with animated coin/die visuals, Matplotlib charts, and Qiskit `mpl` circuit diagrams.
5. **Verification:** Validated all quantum logic with `pytest` (37 tests) and verified all six Streamlit pages and interactive buttons using `streamlit.testing.v1.AppTest`.

---

## 10. Quantum Circuit Explanation

### 10.1 Single-Qubit Coin Flip Circuit
A single qubit starts in `|0⟩`. Applying the Hadamard gate yields:

```
H |0⟩ = (1/√2) (|0⟩ + |1⟩)
```

Measuring in the computational (`Z`) basis collapses the state to `0` (`HEADS`) with probability `|1/√2|² = 0.5` or `1` (`TAILS`) with probability `|1/√2|² = 0.5`.

```text
     ┌───┐┌─┐
  q: ┤ H ├┤M├
     └───┘└╥┘
c: 1/══════╩═
           0
```

### 10.2 Multi-Qubit Random Bit Generator (N Qubits)
Applying `H` independently to `N` qubits creates an equal superposition over all `2^N` basis states:

```
H⊗N |0⟩⊗N = (1 / √(2^N)) Σ |x⟩,   x ∈ {0, 1}^N
```

Measuring all `N` qubits yields one uniformly sampled `N`-bit binary string. Because `H` and `Z`-basis measurements are Clifford operations, the Gottesman–Knill theorem allows exact stabilizer simulation for 32+ qubits in milliseconds and kilobytes of memory (avoiding the ~64 GB RAM required for a dense 32-qubit statevector).

### 10.3 Quantum Dice Circuit (3 Qubits + Rejection Sampling)
Three Hadamard-prepared qubits produce 8 equally likely outcomes (`000` = 0 to `111` = 7), each with probability `1/8 = 12.5%`. Using modulo (`raw % 6 + 1`) would bias faces 1 and 2 (`2/8 = 25%`). Instead, **rejection sampling** discards `000` (0) and `111` (7) and re-runs the 3-qubit circuit until a value in `001` (1) – `110` (6) occurs, yielding an exact probability of `(1/8) / (6/8) = 1/6 ≈ 16.67%` per face.

---

## 11. Implementation

- **`quantum/backend.py`**: Transparent backend loader detecting `AerSimulator` availability and providing official Qiskit `BasicSimulator` / `StabilizerState` fallbacks.
- **`quantum/coin_flip.py`**: `build_coin_flip_circuit`, `get_superposition_probabilities`, `flip_single_coin`, `flip_multiple_coins`.
- **`quantum/random_bits.py`**: `build_random_bits_circuit`, `generate_random_bits` supporting 1–32 qubits with automatic stabilizer selection for `> 16` qubits.
- **`quantum/quantum_dice.py`**: `build_dice_circuit`, `roll_quantum_dice`, `roll_multiple_dice` recording every accepted and rejected measurement attempt.
- **`components/charts.py`**: Dark-themed Matplotlib functions for Heads vs. Tails counts, Observed vs. Theoretical probability distributions, dice frequencies, and Qiskit `mpl` circuit rendering.
- **`components/ui.py`**: Custom CSS theme, hero headers, KPI cards, info cards, virtual coin component, and SVG 6-sided die.
- **`app.py`**: Six-page Streamlit dashboard with session-state history, live chart updates, input validation, and CSV/TXT export buttons.

---

## 12. Results and Discussion

All sample outputs below were generated directly by running the project modules on the local development machine (Python 3.14.7, Qiskit 2.6.3, active fallback backends `Qiskit BasicSimulator` and `Qiskit StabilizerState` due to Windows Smart App Control blocking `qiskit_aer`).

### 12.1 Quantum Coin Flip Sample Runs

| Experiment | Heads (`0`) | Tails (`1`) | Heads % | Tails % | Difference | Backend |
|------------|-------------|-------------|---------|---------|------------|---------|
| Single Flip | 1 | 0 | 100.00% | 0.00% | 1 | Qiskit BasicSimulator |
| 10 Shots | 6 | 4 | 60.00% | 40.00% | 2 | Qiskit BasicSimulator |
| 100 Shots | 59 | 41 | 59.00% | 41.00% | 18 | Qiskit BasicSimulator |
| 1,000 Shots | 489 | 511 | 48.90% | 51.10% | 22 | Qiskit BasicSimulator |

As expected from the Law of Large Numbers, small shot counts (e.g., 10 shots) exhibit noticeable statistical fluctuation, while larger shot counts (1,000 shots) converge closely toward the theoretical `50% / 50%` superposition probability (`Statevector` verified exact `0.5000 / 0.5000`).

### 12.2 Random Bit Generator Sample Outputs

| Length | Binary String | Decimal | Hex | Backend / Method |
|--------|---------------|---------|-----|------------------|
| 1-bit | `1` | `1` | `0x1` | BasicSimulator (`basic_provider`) |
| 4-bit | `1010` | `10` | `0xA` | BasicSimulator (`basic_provider`) |
| 8-bit | `01011101` | `93` | `0x5D` | BasicSimulator (`basic_provider`) |
| 16-bit | `0001111101010101` | `8,021` | `0x1F55` | BasicSimulator (`basic_provider`) |
| 32-bit | `00101110110111101010101110111001` | `786,344,889` | `0x2EDEABB9` | StabilizerState (`stabilizer_state`) |

### 12.3 Quantum Dice Sample Run (60 Rolls)

- **Face Counts:** `{1: 6, 2: 12, 3: 6, 4: 19, 5: 8, 6: 9}` (all 60 accepted values strictly within `1–6`).
- **Rejected Outcomes (`000` or `111`):** `18` total rejections across 78 raw 3-qubit measurements (`18 / 78 ≈ 23.1%`, close to the theoretical `2 / 8 = 25%` rejection rate).

---

## 13. Testing

Automated testing was performed using `pytest -v` (`tests/test_quantum.py`):

- **Total tests collected:** `37`
- **Passed:** `37` (`100%`)
- **Failed:** `0`
- **Duration:** `1.49 seconds`

Tests verify:
1. Active backend detection and status reporting.
2. Correct qubit and classical bit counts for all circuit builders.
3. Exact Hadamard gate placement on every qubit.
4. Measurement presence on every qubit.
5. Exact `0.5 / 0.5` theoretical probabilities from `Statevector`.
6. Single coin flip outputs strictly restricted to `{0, 1}` with matching labels.
7. Multi-shot totals summing accurately to the requested shot count (1 to 1,000) and percentages summing to `100%`.
8. Input validation rejecting invalid shot counts, bit lengths, and dice batch counts.
9. Random bitstring lengths, valid binary characters, exact decimal/hex conversions, and stabilizer usage for 32-bit runs.
10. Quantum dice values strictly within `[1, 6]` and every rejected attempt equal to `0` (`000`) or `7` (`111`).

All six Streamlit dashboard pages and interactive buttons were also verified with `streamlit.testing.v1.AppTest` with zero runtime exceptions.

---

## 14. Limitations

- **Classical Simulation, Not Quantum Hardware:** Results are simulated on a classical CPU via IBM Qiskit simulators (`AerSimulator` or fallback `BasicSimulator` / `StabilizerState`). No physical quantum processor (QPU) was used.
- **OS Security Policy Constraint:** Windows Smart App Control blocked `qiskit_aer`'s unsigned native extension (`controller_wrappers.cp314-win_amd64.pyd`) on the test machine, preventing `AerSimulator` from loading directly there.
- **Ideal Noiseless Model:** Hardware decoherence, gate infidelity, and readout errors are not modeled.
- **Session-Only History:** Uploaded/generated history clears when the browser session resets unless exported via CSV or TXT.

---

## 15. Future Scope

- Connect optionally to real IBM Quantum QPUs via Qiskit Runtime (with user authentication).
- Add selectable noise models (`NoiseModel`) when running under `AerSimulator`.
- Implement formal statistical randomness tests (chi-square uniformity, runs test, Shannon entropy, NIST SP 800-22 subset).
- Add an interactive 3D Bloch sphere visualizer for single-qubit states before and after gates.
- Persist simulation logs in a local SQLite database.

---

## 16. Conclusion

The **Quantum Coin Flip & Random Bit Generator** successfully demonstrates core quantum computing concepts — qubits, Hadamard superposition, measurement collapse, multi-qubit QRNG, and rejection sampling — in a modular, beginner-friendly, visually polished Streamlit dashboard. Automated testing confirmed correct circuit structure, mathematical validity, and graceful handling of platform constraints. By clearly distinguishing quantum simulation from physical quantum hardware and openly reporting the active Qiskit backend, the project upholds strong scientific and engineering integrity.

---

## 17. References

1. IBM Quantum / Qiskit Documentation. https://docs.quantum.ibm.com/
2. Qiskit Aer Documentation. https://qiskit.github.io/qiskit-aer/
3. Nielsen, M. A., & Chuang, I. L. (2010). *Quantum Computation and Quantum Information* (10th Anniversary ed.). Cambridge University Press.
4. Gottesman, D. (1998). *The Heisenberg Representation of Quantum Computers*. arXiv:quant-ph/9807006.
5. Streamlit Documentation. https://docs.streamlit.io/
6. Matplotlib Documentation. https://matplotlib.org/
