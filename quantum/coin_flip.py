"""Quantum coin-flip simulator using a 1-qubit Hadamard circuit.

Physics overview
----------------
1. Start with a single qubit in the basis state ``|0⟩``.
2. Apply a Hadamard (H) gate to place it in an equal superposition:
   ``H|0⟩ = (|0⟩ + |1⟩) / √2``.
3. Measure the qubit in the computational (Z) basis.
   Born's rule gives ``P(0) = |1/√2|² = 0.5`` (HEADS) and
   ``P(1) = |1/√2|² = 0.5`` (TAILS).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from quantum.backend import execute_quantum_circuit

MAX_SHOTS = 100_000


@dataclass(frozen=True)
class CoinFlipResult:
    """Result from a single quantum coin flip (1 shot)."""

    bit: int
    label: str
    counts: Dict[str, int]
    circuit: QuantumCircuit
    backend_name: str
    timestamp: str


@dataclass(frozen=True)
class MultiFlipResult:
    """Aggregated results from running the coin-flip circuit for N shots."""

    total_shots: int
    heads: int
    tails: int
    heads_pct: float
    tails_pct: float
    difference: int
    counts: Dict[str, int]
    outcomes: List[int]
    circuit: QuantumCircuit
    backend_name: str
    timestamp: str


def _utc_timestamp() -> str:
    """Return a readable UTC timestamp string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def build_coin_flip_circuit(add_measurement: bool = True) -> QuantumCircuit:
    """Build a 1-qubit quantum circuit that flips a fair quantum coin.

    Args:
        add_measurement: When True, adds a classical register and measures
            qubit 0 into classical bit 0. Set to False when inspecting the
            statevector prior to measurement collapse.

    Returns:
        A Qiskit ``QuantumCircuit`` implementing ``H`` (and optional measure).
    """
    if add_measurement:
        # 1 qubit (q0) and 1 classical bit (c0) to store the measurement outcome
        qc = QuantumCircuit(1, 1, name="quantum_coin_flip")
        qc.h(0)  # Place qubit q0 into equal superposition (|0⟩ + |1⟩)/√2
        qc.measure(0, 0)  # Collapse superposition to classical bit 0 or 1
    else:
        qc = QuantumCircuit(1, name="hadamard_superposition")
        qc.h(0)
    return qc


def get_superposition_probabilities() -> Dict[str, float]:
    """Compute exact theoretical probabilities before measurement.

    Uses Qiskit's ``Statevector`` on the measurement-free Hadamard circuit.
    """
    qc = build_coin_flip_circuit(add_measurement=False)
    state = Statevector.from_instruction(qc)
    probs = state.probabilities_dict()
    return {
        "0": float(probs.get("0", 0.0)),
        "1": float(probs.get("1", 0.0)),
    }


def flip_single_coin(simulator: Optional[Any] = None) -> CoinFlipResult:
    """Execute one actual Qiskit coin-flip simulation and return HEADS or TAILS.

    Args:
        simulator: Optional reusable Qiskit simulator instance.

    Returns:
        ``CoinFlipResult`` containing the measured bit (0 or 1), label, counts,
        circuit diagram object, active backend name, and timestamp.
    """
    circuit = build_coin_flip_circuit(add_measurement=True)
    counts, memory, backend_name, _ = execute_quantum_circuit(
        circuit,
        shots=1,
        simulator=simulator,
    )

    measured_str = memory[0]
    if measured_str not in ("0", "1"):
        raise RuntimeError(f"Unexpected measurement outcome from simulator: {measured_str!r}")

    bit = int(measured_str)
    label = "HEADS" if bit == 0 else "TAILS"

    return CoinFlipResult(
        bit=bit,
        label=label,
        counts=counts,
        circuit=circuit,
        backend_name=backend_name,
        timestamp=_utc_timestamp(),
    )


def flip_multiple_coins(
    shots: int,
    simulator: Optional[Any] = None,
) -> MultiFlipResult:
    """Execute the 1-qubit Hadamard coin-flip circuit for multiple shots.

    Args:
        shots: Positive integer number of measurement shots (1 to 100,000).
        simulator: Optional reusable Qiskit simulator instance.

    Returns:
        ``MultiFlipResult`` containing exact heads/tails counts, percentages,
        difference, per-shot outcomes, circuit used, and active backend name.

    Raises:
        ValueError: If ``shots`` is not an integer or is outside valid bounds.
    """
    if isinstance(shots, bool) or not isinstance(shots, int):
        raise ValueError("Number of shots must be an integer.")
    if shots < 1 or shots > MAX_SHOTS:
        raise ValueError(f"Number of shots must be between 1 and {MAX_SHOTS:,}.")

    circuit = build_coin_flip_circuit(add_measurement=True)
    raw_counts, memory, backend_name, _ = execute_quantum_circuit(
        circuit,
        shots=shots,
        simulator=simulator,
    )

    heads = int(raw_counts.get("0", 0))
    tails = int(raw_counts.get("1", 0))

    if heads + tails != shots:
        raise RuntimeError(
            f"Measurement count mismatch: expected {shots}, got {heads + tails}."
        )

    outcomes = [int(bit_str) for bit_str in memory]

    return MultiFlipResult(
        total_shots=shots,
        heads=heads,
        tails=tails,
        heads_pct=(heads / shots) * 100.0,
        tails_pct=(tails / shots) * 100.0,
        difference=abs(heads - tails),
        counts={"0": heads, "1": tails},
        outcomes=outcomes,
        circuit=circuit,
        backend_name=backend_name,
        timestamp=_utc_timestamp(),
    )
