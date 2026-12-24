# Screenshots Guide (For Internship Report Submission)

This guide lists the recommended screenshots to capture from the running Streamlit application (`streamlit run app.py`) and include in your internship report or presentation.

## Tips Before Capturing
- Open the app in a maximized browser window (1920×1080 or 1440×900 recommended).
- Perform at least one single coin flip, one multi-shot simulation (e.g., 1000 shots), one 8-bit or 32-bit random bitstring generation, and a few quantum dice rolls before capturing the **Statistics & Export** page so all charts and tables contain real data.
- Use `Win + Shift + S` (Windows Snipping Tool) for crisp PNG screenshots.

## Recommended Screenshot Checklist

| # | Filename | Page | What to Show |
|---|----------|------|--------------|
| 1 | `01_home_dashboard.png` | Home Dashboard | Hero banner, KPI cards, quantum intro cards, and the 1-qubit Hadamard preview circuit. |
| 2 | `02_single_coin_flip.png` | Quantum Coin Flip | Virtual coin showing a HEADS (`\|0⟩`) or TAILS (`\|1⟩`) result, measurement bit readout, and Qiskit circuit diagram. |
| 3 | `03_multiple_coin_flips.png` | Quantum Coin Flip | Multiple coin flips section after running **1000 shots**, showing heads/tails counts, percentages, and bar chart. |
| 4 | `04_random_bit_8bit.png` | Random Bit Generator | 8-bit binary string, decimal/hex conversion, qubit count, and 8-qubit Hadamard circuit diagram. |
| 5 | `05_random_bit_32bit.png` | Random Bit Generator | 32-bit binary string showing the `stabilizer` simulator badge and decimal equivalent. |
| 6 | `06_quantum_dice.png` | Quantum Dice | Rolled die face (1–6), attempts table (showing accepted/rejected 3-bit states if any occurred), and frequency chart. |
| 7 | `07_statistics_charts.png` | Statistics & Export | Cumulative KPIs, Heads vs Tails bar chart, Observed vs Theoretical 50% probability chart. |
| 8 | `08_history_export.png` | Statistics & Export | Measurement results table and CSV/TXT download buttons. |
| 9 | `09_learn_quantum.png` | Learn Quantum | Educational tab displaying Hadamard gate explanation and circuit diagram. |
| 10 | `10_pytest_results.png` | Terminal | Output of `pytest -v` showing all automated tests passing. |

## Embedding in Markdown / Word
Place captured images inside a `docs/images/` folder (create it when ready) and reference them in your report using:
```markdown
![Home Dashboard](images/01_home_dashboard.png)
```
