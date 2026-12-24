"""Automated unit tests for quantum simulation modules.

Run with:
    pytest -v
"""

from __future__ import annotations

import pytest

from quantum.backend import (
    create_default_simulator,
    create_stabilizer_simulator,
    get_backend_status,
)
from quantum.coin_flip import (
    build_coin_flip_circuit,
    flip_multiple_coins,
    flip_single_coin,
    get_superposition_probabilities,
)
from quantum.quantum_dice import (
    build_dice_circuit,
    roll_multiple_dice,
    roll_quantum_dice,
)
from quantum.random_bits import (
    SUPPORTED_BIT_LENGTHS,
    build_random_bits_circuit,
    generate_random_bits,
)


@pytest.fixture(scope="module")
def default_sim():
    """Shared default Qiskit simulator backend for faster test execution."""
    return create_default_simulator()


@pytest.fixture(scope="module")
def stabilizer_sim():
    """Shared stabilizer simulator (Aer stabilizer or None -> StabilizerState)."""
    return create_stabilizer_simulator()


# ---------------------------------------------------------------------------
# 1. Backend detection & quantum circuit creation tests
# ---------------------------------------------------------------------------
def test_backend_status_is_valid() -> None:
    status = get_backend_status()
    assert status.display_name
    assert status.short_label in ("AerSimulator", "BasicSimulator")


def test_coin_flip_circuit_creation() -> None:
    qc = build_coin_flip_circuit(add_measurement=True)
    assert qc.num_qubits == 1
    assert qc.num_clbits == 1

    qc_no_meas = build_coin_flip_circuit(add_measurement=False)
    assert qc_no_meas.num_qubits == 1
    assert qc_no_meas.num_clbits == 0


def test_random_bits_circuit_creation() -> None:
    for n in SUPPORTED_BIT_LENGTHS:
        qc = build_random_bits_circuit(n)
        assert qc.num_qubits == n
        assert qc.num_clbits == n


def test_dice_circuit_creation() -> None:
    qc = build_dice_circuit()
    assert qc.num_qubits == 3
    assert qc.num_clbits == 3


# ---------------------------------------------------------------------------
# 2. Hadamard gate application tests
# ---------------------------------------------------------------------------
def test_coin_flip_has_hadamard_gate() -> None:
    qc = build_coin_flip_circuit(add_measurement=True)
    assert qc.count_ops().get("h", 0) == 1


@pytest.mark.parametrize("num_bits", SUPPORTED_BIT_LENGTHS)
def test_random_bits_has_hadamard_on_every_qubit(num_bits: int) -> None:
    qc = build_random_bits_circuit(num_bits)
    assert qc.count_ops().get("h", 0) == num_bits


def test_dice_circuit_has_three_hadamard_gates() -> None:
    qc = build_dice_circuit()
    assert qc.count_ops().get("h", 0) == 3


# ---------------------------------------------------------------------------
# 3. Measurement presence tests
# ---------------------------------------------------------------------------
def test_coin_flip_has_measurement() -> None:
    qc = build_coin_flip_circuit(add_measurement=True)
    assert qc.count_ops().get("measure", 0) == 1


@pytest.mark.parametrize("num_bits", SUPPORTED_BIT_LENGTHS)
def test_random_bits_has_all_measurements(num_bits: int) -> None:
    qc = build_random_bits_circuit(num_bits)
    assert qc.count_ops().get("measure", 0) == num_bits


def test_dice_circuit_has_three_measurements() -> None:
    qc = build_dice_circuit()
    assert qc.count_ops().get("measure", 0) == 3


def test_superposition_probabilities_are_equal() -> None:
    probs = get_superposition_probabilities()
    assert pytest.approx(probs["0"], abs=1e-9) == 0.5
    assert pytest.approx(probs["1"], abs=1e-9) == 0.5


# ---------------------------------------------------------------------------
# 4. Coin flip result validity tests
# ---------------------------------------------------------------------------
def test_single_coin_flip_returns_only_zero_or_one(default_sim) -> None:
    for _ in range(15):
        res = flip_single_coin(simulator=default_sim)
        assert res.bit in (0, 1)
        assert res.label == ("HEADS" if res.bit == 0 else "TAILS")
        assert sum(res.counts.values()) == 1
        assert "Qiskit" in res.backend_name


# ---------------------------------------------------------------------------
# 5. Multiple-shot count tests
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("shots", [1, 10, 50, 100, 500, 1000])
def test_multiple_coin_flips_sum_to_shots(shots: int, default_sim) -> None:
    res = flip_multiple_coins(shots, simulator=default_sim)
    assert res.total_shots == shots
    assert res.heads + res.tails == shots
    assert len(res.outcomes) == shots
    assert set(res.outcomes).issubset({0, 1})
    assert pytest.approx(res.heads_pct + res.tails_pct, abs=1e-9) == 100.0
    assert res.difference == abs(res.heads - res.tails)


def test_multiple_coin_flips_invalid_input() -> None:
    with pytest.raises(ValueError):
        flip_multiple_coins(0)
    with pytest.raises(ValueError):
        flip_multiple_coins(-5)
    with pytest.raises(ValueError):
        flip_multiple_coins(10.5)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        flip_multiple_coins(True)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# 6 & 7. Random bitstring length and decimal conversion tests
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("num_bits", SUPPORTED_BIT_LENGTHS)
def test_random_bits_length_and_decimal_conversion(num_bits: int, stabilizer_sim) -> None:
    res = generate_random_bits(num_bits, simulator=stabilizer_sim)
    assert len(res.bitstring) == num_bits
    assert set(res.bitstring).issubset({"0", "1"})
    assert res.num_qubits == num_bits
    assert res.decimal_value == int(res.bitstring, 2)
    assert int(res.hex_value, 16) == res.decimal_value


def test_random_bits_32_uses_stabilizer_by_default() -> None:
    res = generate_random_bits(32)
    assert len(res.bitstring) == 32
    assert res.simulator_method in ("stabilizer", "stabilizer_state")
    assert res.decimal_value == int(res.bitstring, 2)


def test_random_bits_invalid_length() -> None:
    with pytest.raises(ValueError):
        generate_random_bits(0)
    with pytest.raises(ValueError):
        generate_random_bits(33)
    with pytest.raises(ValueError):
        generate_random_bits("8")  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# 8. Quantum dice range and rejection sampling tests
# ---------------------------------------------------------------------------
def test_quantum_dice_valid_range(default_sim) -> None:
    for _ in range(30):
        res = roll_quantum_dice(simulator=default_sim)
        assert 1 <= res.value <= 6
        assert res.value == res.raw_decimal
        assert len(res.raw_bitstring) == 3
        assert int(res.raw_bitstring, 2) == res.raw_decimal
        assert res.attempts[-1].accepted is True
        assert res.rejected_count == len(res.attempts) - 1
        # Every rejected attempt must have been 0 (000) or 7 (111)
        for attempt in res.attempts[:-1]:
            assert attempt.accepted is False
            assert attempt.decimal_value in (0, 7)


def test_roll_multiple_dice(default_sim) -> None:
    rolls = roll_multiple_dice(15, simulator=default_sim)
    assert len(rolls) == 15
    assert all(1 <= r.value <= 6 for r in rolls)


def test_roll_multiple_dice_invalid() -> None:
    with pytest.raises(ValueError):
        roll_multiple_dice(0)
    with pytest.raises(ValueError):
        roll_multiple_dice(501)
