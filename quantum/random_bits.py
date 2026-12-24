"""Quantum random bitstring generator using multi-qubit Hadamard circuits.

Engineering note
----------------
Simulating a general 32-qubit statevector requires 2^32 complex amplitudes
(~64 GB of RAM), which is impractical on a personal laptop. However, this
circuit contains **only** Hadamard (H) gates and computational-basis
measurements — all Clifford operations. By the Gottesman–Knill theorem,
stabilizer simulation (Qiskit Aer's ``method="stabilizer"`` or Qiskit core's
``StabilizerState``) computes the **exact** quantum measurement distribution
for 1 to 32+ qubits in milliseconds and only a few kilobytes of memory.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Optional, Tuple

from qiskit import QuantumCircuit

from quantum.backend import execute_quantum_circuit

SUPPORTED_BIT_LENGTHS: Tuple[int, ...] = (1, 4, 8, 16, 32)
MIN_BITS = 1
MAX_BITS = 32


@dataclass(frozen=True)
class RandomBitsResult:
    """Result from generating a quantum random bitstring."""

    bitstring: str
    decimal_value: int
    hex_value: str
    num_qubits: int
    backend_name: str
    simulator_method: str
    counts: Dict[str, int]
    circuit: QuantumCircuit
    timestamp: str


def _utc_timestamp() -> str:
    """Return a readable UTC timestamp string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def build_random_bits_circuit(num_bits: int) -> QuantumCircuit:
    """Build an N-qubit circuit with Hadamard gates and full measurement.

    Args:
        num_bits: Number of random bits (and qubits) to create (1 to 32).

    Returns:
        A Qiskit ``QuantumCircuit`` with ``num_bits`` qubits, an H gate on
        every qubit, and a measurement from each qubit to its classical bit.

    Raises:
        ValueError: If ``num_bits`` is not an integer between 1 and 32.
    """
    if isinstance(num_bits, bool) or not isinstance(num_bits, int):
        raise ValueError("num_bits must be an integer.")
    if num_bits < MIN_BITS or num_bits > MAX_BITS:
        raise ValueError(f"num_bits must be between {MIN_BITS} and {MAX_BITS}.")

    # Create N qubits and N classical bits
    qc = QuantumCircuit(num_bits, num_bits, name=f"quantum_qrng_{num_bits}bit")

    # Apply a Hadamard gate to every qubit to build a uniform superposition
    # over all 2^N possible binary strings: (1/sqrt(2^N)) * sum_x |x⟩
    qc.h(range(num_bits))

    # Measure every qubit into its corresponding classical bit
    qc.measure(range(num_bits), range(num_bits))
    return qc


def generate_random_bits(
    num_bits: int,
    simulator: Optional[Any] = None,
) -> RandomBitsResult:
    """Generate a random binary string of length ``num_bits`` using Qiskit.

    Args:
        num_bits: Number of qubits/bits to generate (1 to 32).
        simulator: Optional reusable Qiskit simulator instance.

    Returns:
        ``RandomBitsResult`` containing the measured bitstring, decimal value,
        hex representation, qubit count, circuit, backend name, and method.
    """
    circuit = build_random_bits_circuit(num_bits)
    counts, memory, backend_name, method = execute_quantum_circuit(
        circuit,
        shots=1,
        simulator=simulator,
        prefer_stabilizer=(num_bits > 16),
    )

    # Read the single measured bitstring directly from simulator memory
    bitstring = memory[0].replace(" ", "")
    if len(bitstring) != num_bits or not set(bitstring).issubset({"0", "1"}):
        raise RuntimeError(
            f"Unexpected bitstring from simulator: {bitstring!r} (expected length {num_bits})."
        )

    decimal_value = int(bitstring, 2)
    hex_digits = (num_bits + 3) // 4
    hex_value = f"0x{decimal_value:0{hex_digits}X}"

    return RandomBitsResult(
        bitstring=bitstring,
        decimal_value=decimal_value,
        hex_value=hex_value,
        num_qubits=num_bits,
        backend_name=backend_name,
        simulator_method=method,
        counts=counts,
        circuit=circuit,
        timestamp=_utc_timestamp(),
    )
