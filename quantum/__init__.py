"""Quantum simulation package for Quantum Coin Flip & Random Bit Generator.

All randomness in this package is produced exclusively by executing Qiskit
``QuantumCircuit`` objects through Qiskit simulators (``AerSimulator`` when
available, or IBM Qiskit's official ``BasicSimulator`` / ``StabilizerState``
fallback if OS policy blocks ``qiskit_aer``'s unsigned native DLL).
"""

from quantum.backend import (
    BackendStatus,
    create_default_simulator,
    create_stabilizer_simulator,
    execute_quantum_circuit,
    get_backend_status,
)
from quantum.coin_flip import (
    CoinFlipResult,
    MultiFlipResult,
    build_coin_flip_circuit,
    flip_multiple_coins,
    flip_single_coin,
    get_superposition_probabilities,
)
from quantum.quantum_dice import (
    DiceAttempt,
    QuantumDiceResult,
    build_dice_circuit,
    roll_multiple_dice,
    roll_quantum_dice,
)
from quantum.random_bits import (
    SUPPORTED_BIT_LENGTHS,
    RandomBitsResult,
    build_random_bits_circuit,
    generate_random_bits,
)

__all__ = [
    "BackendStatus",
    "create_default_simulator",
    "create_stabilizer_simulator",
    "execute_quantum_circuit",
    "get_backend_status",
    "CoinFlipResult",
    "MultiFlipResult",
    "build_coin_flip_circuit",
    "flip_single_coin",
    "flip_multiple_coins",
    "get_superposition_probabilities",
    "SUPPORTED_BIT_LENGTHS",
    "RandomBitsResult",
    "build_random_bits_circuit",
    "generate_random_bits",
    "DiceAttempt",
    "QuantumDiceResult",
    "build_dice_circuit",
    "roll_multiple_dice",
    "roll_quantum_dice",
]
