"""Unified Qiskit simulator backend loader (AerSimulator with official fallback).

Design rationale
----------------
This module prefers IBM Qiskit's high-performance C++ backend ``AerSimulator``
(``qiskit_aer``). On some Windows systems with Smart App Control / Windows
Defender Application Control enforced, the unsigned native extension inside
``qiskit_aer`` (``controller_wrappers*.pyd``) may be blocked by OS policy.

When that happens, rather than failing completely or faking results with a
classical RNG, this module transparently falls back to IBM Qiskit's official
pure-Python quantum simulators built directly into ``qiskit``:
- ``qiskit.providers.basic_provider.BasicSimulator`` for circuits up to 16 qubits.
- ``qiskit.quantum_info.StabilizerState`` for larger Clifford-only circuits
  (such as 32-qubit Hadamard QRNG), which computes exact quantum sampling in
  milliseconds without needing 64 GB of statevector RAM.

Every execution result reports the **actual** Qiskit backend name and method
so the UI and logs remain 100% honest and transparent.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from qiskit import QuantumCircuit, transpile
from qiskit.providers.basic_provider import BasicSimulator
from qiskit.quantum_info import StabilizerState

# Attempt to import Qiskit AerSimulator once at module load
_AER_CLASS = None
_AER_UNAVAILABLE_REASON: Optional[str] = None

try:
    from qiskit_aer import AerSimulator as _ImportedAerSimulator

    # Test instantiation quickly so runtime DLL errors are caught up front
    _ = _ImportedAerSimulator()
    _AER_CLASS = _ImportedAerSimulator
except Exception as exc:  # pragma: no cover - depends on host OS security policy
    _AER_UNAVAILABLE_REASON = f"{type(exc).__name__}: {exc}"


@dataclass(frozen=True)
class BackendStatus:
    """Metadata describing which Qiskit simulation engine is currently active."""

    aer_available: bool
    display_name: str
    short_label: str
    large_circuit_method: str
    fallback_reason: Optional[str]


def get_backend_status() -> BackendStatus:
    """Return metadata for the currently active Qiskit simulator backend."""
    if _AER_CLASS is not None:
        return BackendStatus(
            aer_available=True,
            display_name="Qiskit AerSimulator",
            short_label="AerSimulator",
            large_circuit_method="stabilizer",
            fallback_reason=None,
        )
    return BackendStatus(
        aer_available=False,
        display_name="Qiskit BasicSimulator (Aer blocked by OS policy)",
        short_label="BasicSimulator",
        large_circuit_method="stabilizer_state",
        fallback_reason=_AER_UNAVAILABLE_REASON,
    )


def create_default_simulator():
    """Instantiate the default Qiskit simulator backend."""
    if _AER_CLASS is not None:
        return _AER_CLASS()
    return BasicSimulator()


def create_stabilizer_simulator():
    """Instantiate a Clifford stabilizer simulator when Aer is available.

    When falling back to core Qiskit, returns ``None`` and
    :func:`execute_quantum_circuit` uses ``qiskit.quantum_info.StabilizerState``.
    """
    if _AER_CLASS is not None:
        return _AER_CLASS(method="stabilizer")
    return None


def execute_quantum_circuit(
    circuit: QuantumCircuit,
    shots: int = 1,
    simulator=None,
    prefer_stabilizer: bool = False,
) -> Tuple[Dict[str, int], List[str], str, str]:
    """Execute a Qiskit ``QuantumCircuit`` and return counts, memory, backend, and method.

    Args:
        circuit: Circuit to execute (with measurements for gate-based backends).
        shots: Number of measurement shots.
        simulator: Optional pre-created simulator instance.
        prefer_stabilizer: If True (e.g., for >16-qubit Clifford circuits), use
            Aer's ``stabilizer`` method or core Qiskit's ``StabilizerState``.

    Returns:
        Tuple ``(counts, memory, backend_label, method_label)``.
    """
    if prefer_stabilizer:
        if simulator is not None and _AER_CLASS is not None and isinstance(simulator, _AER_CLASS):
            compiled = transpile(circuit, simulator)
            result = simulator.run(compiled, shots=shots, memory=True).result()
            method = str(getattr(simulator.options, "method", "stabilizer") or "stabilizer")
            counts = {str(k).replace(" ", ""): int(v) for k, v in result.get_counts().items()}
            memory = [str(bit_str).replace(" ", "") for bit_str in result.get_memory()]
            return counts, memory, "Qiskit AerSimulator", method

        if _AER_CLASS is not None:
            stab_sim = _AER_CLASS(method="stabilizer")
            compiled = transpile(circuit, stab_sim)
            result = stab_sim.run(compiled, shots=shots, memory=True).result()
            counts = {str(k).replace(" ", ""): int(v) for k, v in result.get_counts().items()}
            memory = [str(bit_str).replace(" ", "") for bit_str in result.get_memory()]
            return counts, memory, "Qiskit AerSimulator", "stabilizer"

        # Official Qiskit pure-Python Clifford stabilizer fallback
        unitary_circuit = circuit.remove_final_measurements(inplace=False)
        state = StabilizerState(unitary_circuit)
        memory = [str(bit_str).replace(" ", "") for bit_str in state.sample_memory(shots)]
        counts: Dict[str, int] = {}
        for bit_str in memory:
            counts[bit_str] = counts.get(bit_str, 0) + 1
        return counts, memory, "Qiskit StabilizerState", "stabilizer_state"

    sim = simulator if simulator is not None else create_default_simulator()
    compiled = transpile(circuit, sim)
    result = sim.run(compiled, shots=shots, memory=True).result()

    counts = {str(k).replace(" ", ""): int(v) for k, v in result.get_counts().items()}
    memory = [str(bit_str).replace(" ", "") for bit_str in result.get_memory()]

    if _AER_CLASS is not None and isinstance(sim, _AER_CLASS):
        backend_label = "Qiskit AerSimulator"
        method_label = str(getattr(sim.options, "method", "automatic") or "automatic")
    else:
        backend_label = "Qiskit BasicSimulator"
        method_label = "basic_provider"

    return counts, memory, backend_label, method_label
