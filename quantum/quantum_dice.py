"""Quantum 6-sided dice simulator using a 3-qubit Hadamard circuit.

How rejection sampling guarantees a fair die
--------------------------------------------
Three qubits in uniform superposition produce 8 equally likely outcomes
(``000`` = 0 through ``111`` = 7), each with probability 1/8 = 12.5%.

A standard die has only 6 faces (1 through 6). Using modulo arithmetic
(e.g., ``raw % 6 + 1``) would introduce bias because two faces would occur
with probability 2/8 = 25% while the others would occur with probability
1/8 = 12.5%.

Instead, we use **rejection sampling**:
- If the quantum measurement is ``000`` (0) or ``111`` (7), it is discarded
  and the 3-qubit quantum circuit is executed again.
- The first outcome in ``001`` (1) through ``110`` (6) is accepted.

Every accepted face has an exact probability of ``(1/8) / (6/8) = 1/6``.
No classical random-number generator is used anywhere.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, List, Optional

from qiskit import QuantumCircuit

from quantum.backend import create_default_simulator, execute_quantum_circuit

VALID_DICE_MIN = 1
VALID_DICE_MAX = 6
INVALID_OUTCOMES = (0, 7)


@dataclass(frozen=True)
class DiceAttempt:
    """Record of a single 3-qubit measurement attempt during a dice roll."""

    attempt_number: int
    bitstring: str
    decimal_value: int
    accepted: bool


@dataclass(frozen=True)
class QuantumDiceResult:
    """Final result of a fair quantum 6-sided dice roll."""

    value: int
    raw_bitstring: str
    raw_decimal: int
    attempts: List[DiceAttempt]
    rejected_count: int
    circuit: QuantumCircuit
    backend_name: str
    timestamp: str


def _utc_timestamp() -> str:
    """Return a readable UTC timestamp string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def build_dice_circuit() -> QuantumCircuit:
    """Build a 3-qubit circuit generating uniform binary values 0 to 7."""
    qc = QuantumCircuit(3, 3, name="quantum_dice_3q")
    # Put all 3 qubits into equal superposition: 2^3 = 8 basis states
    qc.h([0, 1, 2])
    # Measure each qubit into its matching classical bit
    qc.measure([0, 1, 2], [0, 1, 2])
    return qc


def roll_quantum_dice(
    simulator: Optional[Any] = None,
    max_attempts: int = 100,
) -> QuantumDiceResult:
    """Roll a fair 6-sided die using 3-qubit quantum rejection sampling.

    Args:
        simulator: Optional reusable Qiskit simulator instance.
        max_attempts: Safety cap on consecutive re-rolls (default 100).

    Returns:
        ``QuantumDiceResult`` containing the accepted value (1–6), the raw
        3-bit string, full list of attempts (including any rejected 0 or 7),
        rejected count, circuit, active backend name, and timestamp.
    """
    if isinstance(max_attempts, bool) or not isinstance(max_attempts, int) or max_attempts < 1:
        raise ValueError("max_attempts must be a positive integer.")

    sim = simulator if simulator is not None else create_default_simulator()
    circuit = build_dice_circuit()

    attempts: List[DiceAttempt] = []
    for attempt_idx in range(1, max_attempts + 1):
        _, memory, backend_name, _ = execute_quantum_circuit(
            circuit,
            shots=1,
            simulator=sim,
        )
        raw_bitstring = memory[0].replace(" ", "")
        raw_decimal = int(raw_bitstring, 2)

        is_valid = VALID_DICE_MIN <= raw_decimal <= VALID_DICE_MAX
        attempts.append(
            DiceAttempt(
                attempt_number=attempt_idx,
                bitstring=raw_bitstring,
                decimal_value=raw_decimal,
                accepted=is_valid,
            )
        )

        if is_valid:
            return QuantumDiceResult(
                value=raw_decimal,
                raw_bitstring=raw_bitstring,
                raw_decimal=raw_decimal,
                attempts=attempts,
                rejected_count=attempt_idx - 1,
                circuit=circuit,
                backend_name=backend_name,
                timestamp=_utc_timestamp(),
            )

    raise RuntimeError(
        f"Quantum dice did not produce a value in [1, 6] within {max_attempts} attempts."
    )


def roll_multiple_dice(
    num_rolls: int,
    simulator: Optional[Any] = None,
) -> List[QuantumDiceResult]:
    """Perform multiple fair quantum dice rolls."""
    if isinstance(num_rolls, bool) or not isinstance(num_rolls, int) or num_rolls < 1:
        raise ValueError("num_rolls must be a positive integer.")
    if num_rolls > 500:
        raise ValueError("num_rolls must be 500 or fewer for responsive simulation.")

    sim = simulator if simulator is not None else create_default_simulator()
    return [roll_quantum_dice(simulator=sim) for _ in range(num_rolls)]
