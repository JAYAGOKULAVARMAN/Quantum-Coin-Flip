"""Quantum Coin Flip & Random Bit Generator — Streamlit Dashboard.

An educational quantum computing internship project built with IBM Qiskit,
Streamlit, and Matplotlib. Every coin flip, random bitstring, and dice roll
is produced by executing an actual Qiskit ``QuantumCircuit`` through Qiskit
simulators — never by a classical pseudo-random number generator.
"""

from __future__ import annotations

import warnings
from typing import Dict, List

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from qiskit import QuantumCircuit

from components.charts import (
    render_circuit_figure,
    render_convergence_chart,
    render_dice_distribution,
    render_heads_tails_bar,
    render_probability_distribution,
)
from components.ui import (
    inject_custom_css,
    render_bit_tiles,
    render_feature_card,
    render_flip_history_pills,
    render_hero_header,
    render_info_card,
    render_metric_card,
    render_section_label,
    render_sidebar_brand,
    render_virtual_coin,
    render_virtual_dice,
)
from quantum.backend import (
    create_default_simulator,
    create_stabilizer_simulator,
    get_backend_status,
)
from quantum.coin_flip import (
    MAX_SHOTS,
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

BACKEND_STATUS = get_backend_status()

# ---------------------------------------------------------------------------
# Page configuration & design system
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Quantum Coin Flip & Random Bit Generator",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_custom_css()


# ---------------------------------------------------------------------------
# Cached simulator backends
# ---------------------------------------------------------------------------
@st.cache_resource
def get_default_simulator():
    """Return a cached Qiskit simulator backend (AerSimulator or BasicSimulator)."""
    return create_default_simulator()


@st.cache_resource
def get_stabilizer_simulator():
    """Return a cached Clifford stabilizer backend when Aer is available."""
    return create_stabilizer_simulator()


# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------
def init_session_state() -> None:
    """Initialize all persistent session-state containers."""
    defaults = {
        "last_coin_flip": None,        # CoinFlipResult
        "last_multi_flip": None,       # MultiFlipResult
        "last_random_bits": None,      # RandomBitsResult
        "last_dice_roll": None,        # QuantumDiceResult
        "coin_records": [],            # List[dict] per-shot coin measurements
        "batch_history": [],           # List[dict] summary per single/multi flip run
        "bitstring_history": [],       # List[dict] generated bitstrings
        "dice_history": [],            # List[dict] accepted quantum dice rolls
        "recent_single_flips": [],     # List[int] last 12 single flips for visual pills
        "flip_counter": 0,             # Triggers coin flip animation replay
        "total_heads": 0,
        "total_tails": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session_state()


def _record_coin_outcomes(outcomes: List[int], source: str, timestamp: str) -> None:
    """Store measured coin outcomes in session state and update cumulative totals."""
    heads_in_batch = sum(1 for b in outcomes if b == 0)
    tails_in_batch = len(outcomes) - heads_in_batch
    shots = len(outcomes)

    st.session_state.total_heads += heads_in_batch
    st.session_state.total_tails += tails_in_batch

    st.session_state.batch_history.append(
        {
            "Timestamp": timestamp,
            "Source": source,
            "Shots": shots,
            "Heads (0)": heads_in_batch,
            "Tails (1)": tails_in_batch,
            "Heads %": round(heads_in_batch / shots * 100.0, 2),
            "Tails %": round(tails_in_batch / shots * 100.0, 2),
        }
    )

    # Cap stored individual rows at 20,000 to keep browser responsive
    start_idx = len(st.session_state.coin_records) + 1
    remaining_cap = max(0, 20_000 - len(st.session_state.coin_records))
    for offset, bit in enumerate(outcomes[:remaining_cap]):
        st.session_state.coin_records.append(
            {
                "Measurement #": start_idx + offset,
                "Timestamp": timestamp,
                "Source": source,
                "Measured Bit": bit,
                "Outcome": "HEADS" if bit == 0 else "TAILS",
            }
        )


def _display_circuit(
    circuit: QuantumCircuit,
    fold: int = 24,
    expand_ascii: bool = False,
    show_ascii_expander: bool = True,
) -> None:
    """Render both a dark-themed Matplotlib Qiskit circuit and optional ASCII text."""
    try:
        fig = render_circuit_figure(circuit, fold=fold)
        st.pyplot(fig, width="stretch")
        plt.close(fig)
    except Exception as exc:
        st.warning(f"Graphical circuit diagram unavailable ({exc}). Showing ASCII circuit instead.")
        expand_ascii = True
        show_ascii_expander = True

    if show_ascii_expander:
        with st.expander("View Text / ASCII Circuit Diagram", expanded=expand_ascii):
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message=".*encoding cp1252.*", category=RuntimeWarning)
                text_diagram = str(circuit.draw(output="text"))
            st.code(text_diagram, language="text")


def _reset_session_history() -> None:
    """Clear accumulated simulation history inside the current browser session."""
    for key in (
        "last_coin_flip",
        "last_multi_flip",
        "last_random_bits",
        "last_dice_roll",
    ):
        st.session_state[key] = None
    for key in (
        "coin_records",
        "batch_history",
        "bitstring_history",
        "dice_history",
        "recent_single_flips",
    ):
        st.session_state[key] = []
    st.session_state.flip_counter = 0
    st.session_state.total_heads = 0
    st.session_state.total_tails = 0


# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------
with st.sidebar:
    render_sidebar_brand()

    page = st.radio(
        "Workspace",
        options=[
            "🏠  Home Dashboard",
            "🪙  Quantum Coin Flip",
            "🔢  Random Bit Generator",
            "🎲  Quantum Dice",
            "📊  Statistics & Export",
            "🎓  Learn Quantum",
        ],
        index=0,
    )

    st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)
    render_section_label("Live Session")
    total_flips = st.session_state.total_heads + st.session_state.total_tails
    st.markdown(
        f"""
        <div class="sidebar-stats-grid">
            <div class="sidebar-stat-chip">
                <div class="sidebar-stat-num">{total_flips:,}</div>
                <div class="sidebar-stat-lbl">Flips</div>
            </div>
            <div class="sidebar-stat-chip">
                <div class="sidebar-stat-num">{len(st.session_state.bitstring_history):,}</div>
                <div class="sidebar-stat-lbl">Bits</div>
            </div>
            <div class="sidebar-stat-chip">
                <div class="sidebar-stat-num">{len(st.session_state.dice_history):,}</div>
                <div class="sidebar-stat-lbl">Dice</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    fallback_badge = (
        "<div class='status-fallback'><code>qiskit_aer</code> DLL was blocked by Windows "
        "Application Control, so official pure-Python Qiskit simulators are running.</div>"
        if not BACKEND_STATUS.aer_available
        else ""
    )
    st.markdown(
        f"""
        <div class="sidebar-note">
            <div class="status-row"><span class="status-dot"></span>{BACKEND_STATUS.short_label} Active</div>
            <div>Classical simulation of IBM Qiskit circuits. No physical quantum hardware is connected.</div>
            {fallback_badge}
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# PAGE 1: HOME DASHBOARD
# ---------------------------------------------------------------------------
def page_home() -> None:
    render_hero_header(
        title="Quantum Coin Flip & Random Bit Generator",
        subtitle=(
            "Experience how quantum superposition and measurement create unbiased binary outcomes. "
            "Every flip, bitstring, and dice roll executes an actual IBM Qiskit QuantumCircuit "
            f"on {BACKEND_STATUS.short_label} — zero classical PRNG shortcuts."
        ),
        badge=f"IBM Qiskit · {BACKEND_STATUS.short_label} · Internship Project",
    )

    total = st.session_state.total_heads + st.session_state.total_tails
    heads = st.session_state.total_heads
    tails = st.session_state.total_tails
    heads_pct = (heads / total * 100.0) if total > 0 else 50.0
    tails_pct = (tails / total * 100.0) if total > 0 else 50.0

    render_section_label("Overview")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_metric_card("Total Coin Flips", f"{total:,}", "Cumulative Qiskit shots", "purple")
    with c2:
        render_metric_card(
            "Heads / Tails",
            f"{heads:,} / {tails:,}" if total > 0 else "0 / 0",
            f"{heads_pct:.1f}% vs {tails_pct:.1f}%" if total > 0 else "Ideal split: 50% / 50%",
            "blue",
        )
    with c3:
        render_metric_card(
            "Bitstrings Created",
            f"{len(st.session_state.bitstring_history):,}",
            "1 to 32 qubits per run",
            "cyan",
        )
    with c4:
        render_metric_card(
            "Quantum Dice Rolls",
            f"{len(st.session_state.dice_history):,}",
            "Unbiased 3-qubit rolls",
            "emerald",
        )

    st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

    left, right = st.columns([1.22, 1])
    with left:
        render_info_card(
            "Why Quantum Randomness?",
            f"""
            <p>Regular programming functions like <code>random.randint()</code> use <strong>math formulas</strong>
            called pseudo-random generators — given the same starting seed, they repeat the exact same numbers.</p>
            <p>This app uses a <strong>Hadamard (H) gate</strong> on Qiskit <strong>{BACKEND_STATUS.short_label}</strong>
            to place a qubit into a perfect 50/50 superposition. Measuring it collapses the state to
            <code>0</code> (HEADS) or <code>1</code> (TAILS):</p>
            """,
        )
        st.latex(
            r"\begin{aligned}"
            r"H|0\rangle &= \frac{|0\rangle + |1\rangle}{\sqrt{2}} \\"
            r"P(0) &= P(1) = \left|\frac{1}{\sqrt{2}}\right|^2 = 0.5"
            r"\end{aligned}"
        )

        probs = get_superposition_probabilities()
        p1, p2 = st.columns(2)
        with p1:
            render_metric_card("Theory · P(|0⟩)", f"{probs['0']*100:.1f}%", "Exact Statevector", "purple")
        with p2:
            render_metric_card("Theory · P(|1⟩)", f"{probs['1']*100:.1f}%", "Exact Statevector", "blue")

    with right:
        render_info_card(
            "Inside the 1-Qubit Circuit",
            "<p>Start with qubit <code>|0⟩</code>, apply a Hadamard gate <code>H</code> to split it 50/50, then measure into classical bit <code>c0</code>.</p>",
        )
        preview_qc = build_coin_flip_circuit(add_measurement=True)
        _display_circuit(preview_qc)

    st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)
    render_section_label("Explore the Suite")
    f1, f2, f3 = st.columns(3)
    with f1:
        render_feature_card(
            "01 · COIN FLIP",
            "🪙 Single & Batch Flips",
            "Flip an animated quantum coin or run up to 100,000 shots to watch probabilities converge to 50/50.",
        )
    with f2:
        render_feature_card(
            "02 · QRNG",
            "🔢 Multi-Qubit Random Bits",
            "Generate 1, 4, 8, 16, or 32-bit binary numbers using parallel Hadamard gates and glowing bit tiles.",
        )
    with f3:
        render_feature_card(
            "03 · FAIR DICE",
            "🎲 3-Qubit Quantum Dice",
            "Roll fair values 1–6 via rejection sampling, cleanly discarding 000 (0) and 111 (7) with zero bias.",
        )


# ---------------------------------------------------------------------------
# PAGE 2: QUANTUM COIN FLIP (SINGLE + MULTIPLE)
# ---------------------------------------------------------------------------
def page_coin_flip() -> None:
    render_hero_header(
        title="Quantum Coin Flip Simulator",
        subtitle=(
            "Flip a single qubit through a Hadamard gate to watch superposition collapse into "
            f"HEADS (0) or TAILS (1) on Qiskit {BACKEND_STATUS.short_label}."
        ),
        badge="1-Qubit Hadamard Circuit",
    )

    tab_single, tab_multi = st.tabs(["🪙  Single Coin Flip", "📈  Multiple Flips (Shots)"])

    # ---- Single Flip ----
    with tab_single:
        col_coin, col_details = st.columns([1.05, 1.45])
        with col_coin:
            last_res = st.session_state.last_coin_flip
            if last_res is not None:
                render_virtual_coin(
                    last_res.label,
                    last_res.bit,
                    flip_key=st.session_state.flip_counter,
                )
            else:
                render_virtual_coin(None, None, flip_key=0)

            b_left, b_mid, b_right = st.columns([0.35, 2.3, 0.35])
            with b_mid:
                if st.button("⚛️ Flip Quantum Coin", type="primary", width="stretch", key="btn_flip_single"):
                    try:
                        res = flip_single_coin(simulator=get_default_simulator())
                        st.session_state.last_coin_flip = res
                        st.session_state.flip_counter += 1
                        st.session_state.recent_single_flips = (
                            st.session_state.recent_single_flips + [res.bit]
                        )[-12:]
                        _record_coin_outcomes([res.bit], "Single Coin Flip", res.timestamp)
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Simulation failed: {exc}")

            render_flip_history_pills(st.session_state.recent_single_flips)

        with col_details:
            if last_res is not None:
                render_section_label("Latest Measurement")
                m1, m2 = st.columns(2)
                with m1:
                    render_metric_card("Measured Bit", str(last_res.bit), last_res.backend_name, "purple")
                with m2:
                    render_metric_card("Coin Outcome", last_res.label, "0 = HEADS · 1 = TAILS", "blue")

                st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
                st.caption(
                    f"Shots: **1** &nbsp;|&nbsp; Raw Qiskit Counts: `{last_res.counts}` &nbsp;|&nbsp; {last_res.timestamp}"
                )
                render_section_label("Circuit Executed")
                _display_circuit(last_res.circuit)
            else:
                render_info_card(
                    "Ready for Measurement",
                    f"""
                    <p>Right now the qubit sits in equal superposition <code>(|0⟩ + |1⟩) / √2</code> —
                    not yet HEADS and not yet TAILS.</p>
                    <p>Click <strong>Flip Quantum Coin</strong> to build a fresh 1-qubit circuit, apply
                    the Hadamard gate, and collapse the qubit on <code>{BACKEND_STATUS.short_label}</code>.</p>
                    """,
                )
                render_section_label("Preview Circuit")
                _display_circuit(build_coin_flip_circuit(add_measurement=True), show_ascii_expander=False)

    # ---- Multiple Flips ----
    with tab_multi:
        render_section_label("Batch Configuration")
        preset_options = ["10", "50", "100", "500", "1000", "Custom"]
        c_sel, c_custom, c_btn = st.columns([1.2, 1.1, 1.3])

        with c_sel:
            choice = st.selectbox("Number of Shots", preset_options, index=2)
        with c_custom:
            if choice == "Custom":
                shots = int(
                    st.number_input(
                        "Custom Shot Count",
                        min_value=1,
                        max_value=MAX_SHOTS,
                        value=250,
                        step=10,
                        help=f"Enter an integer between 1 and {MAX_SHOTS:,}.",
                    )
                )
            else:
                shots = int(choice)
                st.text_input("Selected Shots", value=f"{shots:,}", disabled=True)

        with c_btn:
            st.markdown("<div style='height: 1.72rem;'></div>", unsafe_allow_html=True)
            run_multi = st.button("🚀 Run Simulation", type="primary", width="stretch", key="btn_flip_multi")

        if run_multi:
            try:
                with st.spinner(f"Running {shots:,} quantum shots on {BACKEND_STATUS.short_label}..."):
                    multi_res = flip_multiple_coins(shots, simulator=get_default_simulator())
                st.session_state.last_multi_flip = multi_res
                _record_coin_outcomes(
                    multi_res.outcomes,
                    f"Batch ({shots:,} shots)",
                    multi_res.timestamp,
                )
                st.success(f"Completed {shots:,} coin flips on {multi_res.backend_name}.")
            except ValueError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Simulation error: {exc}")

        multi = st.session_state.last_multi_flip
        if multi is not None:
            render_section_label("Batch Summary")
            row1 = st.columns(3)
            with row1[0]:
                render_metric_card("Total Shots", f"{multi.total_shots:,}", "Measurements run", "purple")
            with row1[1]:
                render_metric_card("Heads (0)", f"{multi.heads:,}", "Count", "blue")
            with row1[2]:
                render_metric_card("Tails (1)", f"{multi.tails:,}", "Count", "cyan")

            st.markdown("<div style='height: 0.55rem;'></div>", unsafe_allow_html=True)
            row2 = st.columns(3)
            with row2[0]:
                render_metric_card("Heads %", f"{multi.heads_pct:.2f}%", "Observed share", "emerald")
            with row2[1]:
                render_metric_card("Tails %", f"{multi.tails_pct:.2f}%", "Observed share", "purple")
            with row2[2]:
                render_metric_card("Difference", f"{multi.difference:,}", "|Heads − Tails|", "blue")

            st.markdown("<div style='height: 0.85rem;'></div>", unsafe_allow_html=True)
            ch1, ch2 = st.columns(2)
            with ch1:
                fig_bar = render_heads_tails_bar(multi.heads, multi.tails)
                st.pyplot(fig_bar, width="stretch")
                plt.close(fig_bar)
            with ch2:
                fig_prob = render_probability_distribution(multi.heads, multi.tails)
                st.pyplot(fig_prob, width="stretch")
                plt.close(fig_prob)

            st.caption(
                f"Raw counts: `{multi.counts}` &nbsp;|&nbsp; Executed at {multi.timestamp}"
            )
            with st.expander("View Circuit Executed for Batch Run"):
                _display_circuit(multi.circuit)
        else:
            st.info("Pick a shot count above and click **Run Simulation** to generate batch results and charts.")


# ---------------------------------------------------------------------------
# PAGE 3: RANDOM BIT GENERATOR
# ---------------------------------------------------------------------------
def page_random_bits() -> None:
    render_hero_header(
        title="Quantum Random Bit Generator",
        subtitle=(
            "Choose a bit length, place every qubit into equal superposition with a Hadamard gate, "
            "and measure all qubits together to create an unbiased binary number."
        ),
        badge="1 · 4 · 8 · 16 · 32 Qubit QRNG",
    )

    render_section_label("Generator Controls")
    c_sel, c_btn, c_hint = st.columns([1.45, 1.45, 1.1])
    with c_sel:
        num_bits = st.selectbox(
            "Bit Length (Number of Qubits)",
            options=list(SUPPORTED_BIT_LENGTHS),
            index=2,
            format_func=lambda n: f"{n}-bit  ({n} qubit{'s' if n > 1 else ''})",
        )
    with c_btn:
        st.markdown("<div style='height: 1.72rem;'></div>", unsafe_allow_html=True)
        generate_clicked = st.button("⚡ Generate Random Bits", type="primary", width="stretch")
    with c_hint:
        st.markdown("<div style='height: 1.48rem;'></div>", unsafe_allow_html=True)
        st.caption(f"Range: `0` to `{2**num_bits - 1:,}`")

    if num_bits > 16:
        st.caption(
            "ℹ️ **Fast Clifford simulation:** A 32-qubit dense statevector needs ~64 GB of RAM. "
            "Because this circuit uses only Hadamard gates and Z-measurements, exact stabilizer "
            "simulation runs it in milliseconds using kilobytes of memory."
        )

    if generate_clicked:
        try:
            sim = get_stabilizer_simulator() if num_bits > 16 else get_default_simulator()
            res = generate_random_bits(num_bits, simulator=sim)
            st.session_state.last_random_bits = res
            st.session_state.bitstring_history.append(
                {
                    "Timestamp": res.timestamp,
                    "Bits (Qubits)": res.num_qubits,
                    "Binary String": res.bitstring,
                    "Decimal Value": res.decimal_value,
                    "Hex Value": res.hex_value,
                    "Backend": res.backend_name,
                    "Simulator Method": res.simulator_method,
                }
            )
        except Exception as exc:
            st.error(f"Failed to generate quantum random bits: {exc}")

    res = st.session_state.last_random_bits
    if res is not None:
        render_section_label("Generated Binary Output")
        grouped = (
            " ".join(res.bitstring[i : i + 4] for i in range(0, len(res.bitstring), 4))
            if len(res.bitstring) >= 8
            else res.bitstring
        )
        st.markdown(f'<div class="bitstring-box">{grouped}</div>', unsafe_allow_html=True)
        render_bit_tiles(res.bitstring)

        m1, m2 = st.columns(2)
        with m1:
            render_metric_card("Decimal Equivalent", f"{res.decimal_value:,}", "Base-10 value", "purple")
        with m2:
            render_metric_card("Hexadecimal", res.hex_value, "Base-16 value", "blue")
        st.markdown("<div style='height: 0.55rem;'></div>", unsafe_allow_html=True)
        m3, m4 = st.columns(2)
        with m3:
            render_metric_card("Qubits Used", str(res.num_qubits), f"2^{res.num_qubits} possible values", "cyan")
        with m4:
            render_metric_card("Simulator Method", res.simulator_method, res.backend_name, "emerald")

        st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)
        dl1, dl2 = st.columns([1.4, 1.6])
        with dl1:
            st.download_button(
                label="⬇️ Download Bitstring (.txt)",
                data=res.bitstring,
                file_name=f"quantum_{res.num_qubits}bit_random.txt",
                mime="text/plain",
                width="stretch",
            )
        with dl2:
            st.code(res.bitstring, language="text")

        render_section_label("Quantum Circuit Diagram")
        if res.num_qubits > 16:
            st.caption("Scaled for 32 qubits — expand the ASCII diagram below to inspect every wire clearly.")
        _display_circuit(res.circuit, fold=20)
    else:
        render_info_card(
            "Ready to Generate",
            f"<p>Pick your bit length above and click <strong>Generate Random Bits</strong>. Here is the {num_bits}-qubit circuit that will run:</p>",
        )
        _display_circuit(build_random_bits_circuit(num_bits), fold=20)


# ---------------------------------------------------------------------------
# PAGE 4: QUANTUM DICE
# ---------------------------------------------------------------------------
def page_quantum_dice() -> None:
    render_hero_header(
        title="Quantum Dice Simulator",
        subtitle=(
            "Roll a mathematically fair 6-sided die using 3 qubits. Outcomes 000 (0) and 111 (7) "
            "are automatically discarded and re-measured so every face has an exact 1-in-6 chance."
        ),
        badge="3-Qubit Rejection Sampling",
    )

    col_die, col_info = st.columns([1.02, 1.38])
    with col_die:
        last_dice = st.session_state.last_dice_roll
        if last_dice is not None:
            render_virtual_dice(last_dice.value, last_dice.raw_bitstring)
        else:
            render_virtual_dice(None, None)

        if st.button("🎲 Roll Quantum Dice", type="primary", width="stretch"):
            try:
                d_res = roll_quantum_dice(simulator=get_default_simulator())
                st.session_state.last_dice_roll = d_res
                st.session_state.dice_history.append(
                    {
                        "Roll #": len(st.session_state.dice_history) + 1,
                        "Timestamp": d_res.timestamp,
                        "Face Value": d_res.value,
                        "Raw 3-Bit String": d_res.raw_bitstring,
                        "Rejected Attempts": d_res.rejected_count,
                    }
                )
                st.rerun()
            except Exception as exc:
                st.error(f"Dice simulation failed: {exc}")

        st.markdown("<div style='height: 0.4rem;'></div>", unsafe_allow_html=True)
        b_num, b_roll = st.columns([1, 1.5])
        with b_num:
            batch_n = st.number_input("Batch rolls", min_value=5, max_value=120, value=30, step=5, label_visibility="collapsed")
        with b_roll:
            if st.button(f"Roll {int(batch_n)}× Batch", width="stretch"):
                try:
                    rolls = roll_multiple_dice(int(batch_n), simulator=get_default_simulator())
                    st.session_state.last_dice_roll = rolls[-1]
                    for r in rolls:
                        st.session_state.dice_history.append(
                            {
                                "Roll #": len(st.session_state.dice_history) + 1,
                                "Timestamp": r.timestamp,
                                "Face Value": r.value,
                                "Raw 3-Bit String": r.raw_bitstring,
                                "Rejected Attempts": r.rejected_count,
                            }
                        )
                    st.rerun()
                except Exception as exc:
                    st.error(f"Batch dice roll failed: {exc}")

    with col_info:
        render_info_card(
            "How It Stays 100% Fair (3 Simple Steps)",
            f"""
            <ul>
                <li><strong>Step 1 — Superpose:</strong> 3 qubits enter equal superposition, creating 8 equally likely numbers (<code>000</code> = 0 through <code>111</code> = 7).</li>
                <li><strong>Step 2 — Measure:</strong> {BACKEND_STATUS.short_label} collapses the qubits into one 3-bit value.</li>
                <li><strong>Step 3 — Reject 0 &amp; 7:</strong> If the result is <code>000</code> (0) or <code>111</code> (7), we throw it away and re-run the quantum circuit. Only <code>1–6</code> are accepted — avoiding unfair modulo bias!</li>
            </ul>
            """,
        )

        if last_dice is not None:
            render_section_label(
                f"Last Roll Log · {len(last_dice.attempts)} Attempt{'s' if len(last_dice.attempts) != 1 else ''} · {last_dice.rejected_count} Rejected"
            )
            attempts_df = pd.DataFrame(
                [
                    {
                        "#": a.attempt_number,
                        "Bits": a.bitstring,
                        "Dec": a.decimal_value,
                        "Status": "✅ Accepted" if a.accepted else "❌ Rejected",
                    }
                    for a in last_dice.attempts
                ]
            )
            st.dataframe(attempts_df, width="stretch", hide_index=True)

    st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)
    ch_col, cir_col = st.columns([1.25, 1])
    with ch_col:
        render_section_label("Roll Distribution")
        dice_vals = [row["Face Value"] for row in st.session_state.dice_history]
        if dice_vals:
            fig_dice = render_dice_distribution(dice_vals)
            st.pyplot(fig_dice, width="stretch")
            plt.close(fig_dice)
        else:
            st.info("Roll the quantum die to chart how often faces 1–6 appear.")
    with cir_col:
        render_section_label("3-Qubit Dice Circuit")
        _display_circuit(build_dice_circuit())


# ---------------------------------------------------------------------------
# PAGE 5: STATISTICS & EXPORT
# ---------------------------------------------------------------------------
def page_statistics() -> None:
    render_hero_header(
        title="Analytics, History & Export",
        subtitle=(
            "Track cumulative quantum measurement results, watch empirical probabilities converge "
            "toward the ideal 50% line, and download your datasets as CSV or TXT."
        ),
        badge="Live Analytics & Export",
    )

    heads = st.session_state.total_heads
    tails = st.session_state.total_tails
    total = heads + tails
    heads_pct = (heads / total * 100.0) if total > 0 else 0.0
    tails_pct = (tails / total * 100.0) if total > 0 else 0.0
    diff = abs(heads - tails)

    render_section_label("Cumulative Coin-Flip Metrics")
    r1 = st.columns(3)
    with r1[0]:
        render_metric_card("Total Flips", f"{total:,}", "Cumulative shots", "purple")
    with r1[1]:
        render_metric_card("Heads (0)", f"{heads:,}", "Count", "blue")
    with r1[2]:
        render_metric_card("Tails (1)", f"{tails:,}", "Count", "cyan")

    st.markdown("<div style='height: 0.55rem;'></div>", unsafe_allow_html=True)
    r2 = st.columns(3)
    with r2[0]:
        render_metric_card("Heads %", f"{heads_pct:.2f}%", "Observed share", "emerald")
    with r2[1]:
        render_metric_card("Tails %", f"{tails_pct:.2f}%", "Observed share", "purple")
    with r2[2]:
        render_metric_card("Difference", f"{diff:,}", "|Heads − Tails|", "blue")

    if total > 0:
        st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)
        render_section_label("Visual Analytics")
        outcomes_seq = [row["Measured Bit"] for row in st.session_state.coin_records]
        if outcomes_seq:
            fig_conv = render_convergence_chart(outcomes_seq)
            st.pyplot(fig_conv, width="stretch")
            plt.close(fig_conv)

        st.markdown("<div style='height: 0.55rem;'></div>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            fig_bar = render_heads_tails_bar(heads, tails)
            st.pyplot(fig_bar, width="stretch")
            plt.close(fig_bar)
        with c2:
            fig_prob = render_probability_distribution(heads, tails)
            st.pyplot(fig_prob, width="stretch")
            plt.close(fig_prob)
    else:
        st.info("No coin-flip data yet. Run flips on **Quantum Coin Flip** to unlock all three live charts.")

    st.markdown("<div style='height: 0.85rem;'></div>", unsafe_allow_html=True)
    render_section_label("Simulation History & Downloads")
    tab_coin, tab_bits, tab_dice = st.tabs(["🪙  Coin Flip Results", "🔢  Generated Bitstrings", "🎲  Dice Roll History"])

    with tab_coin:
        if st.session_state.batch_history:
            batch_df = pd.DataFrame(st.session_state.batch_history)
            st.markdown("**Run Summary Table**")
            st.dataframe(batch_df, width="stretch", hide_index=True)

            dl1, dl2 = st.columns(2)
            with dl1:
                st.download_button(
                    "⬇️ Run Summary CSV",
                    data=batch_df.to_csv(index=False).encode("utf-8"),
                    file_name="quantum_coin_flip_summary.csv",
                    mime="text/csv",
                    width="stretch",
                )
            with dl2:
                if st.session_state.coin_records:
                    records_df = pd.DataFrame(st.session_state.coin_records)
                    st.download_button(
                        "⬇️ All Measurements CSV",
                        data=records_df.to_csv(index=False).encode("utf-8"),
                        file_name="quantum_coin_flip_measurements.csv",
                        mime="text/csv",
                        width="stretch",
                    )

            if st.session_state.coin_records:
                st.markdown("**Latest Individual Measurements (up to 200 most recent)**")
                rec_preview = pd.DataFrame(st.session_state.coin_records[-200:]).rename(
                    columns={"Measurement #": "#", "Measured Bit": "Bit"}
                )
                st.dataframe(rec_preview, width="stretch", hide_index=True)
        else:
            st.info("Run a coin flip first to view and export CSV results.")

    with tab_bits:
        if st.session_state.bitstring_history:
            bits_df = pd.DataFrame(st.session_state.bitstring_history)
            st.dataframe(bits_df, width="stretch", hide_index=True)

            b_dl1, b_dl2 = st.columns(2)
            with b_dl1:
                st.download_button(
                    "⬇️ Download Bitstrings CSV",
                    data=bits_df.to_csv(index=False).encode("utf-8"),
                    file_name="quantum_random_bitstrings.csv",
                    mime="text/csv",
                    width="stretch",
                )
            with b_dl2:
                txt_lines = "\n".join(row["Binary String"] for row in st.session_state.bitstring_history)
                st.download_button(
                    "⬇️ Download Bitstrings TXT",
                    data=txt_lines.encode("utf-8"),
                    file_name="quantum_random_bitstrings.txt",
                    mime="text/plain",
                    width="stretch",
                )
        else:
            st.info("Generate a bitstring in **Random Bit Generator** to view and export it here.")

    with tab_dice:
        if st.session_state.dice_history:
            dice_df = pd.DataFrame(st.session_state.dice_history)
            st.dataframe(dice_df, width="stretch", hide_index=True)
            st.download_button(
                "⬇️ Download Dice History CSV",
                data=dice_df.to_csv(index=False).encode("utf-8"),
                file_name="quantum_dice_history.csv",
                mime="text/csv",
            )
        else:
            st.info("Roll the die in **Quantum Dice** to view and export results here.")

    st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)
    if st.button("🗑️ Clear Session History", help="Clears in-memory simulation statistics for this browser session only."):
        _reset_session_history()
        st.rerun()


# ---------------------------------------------------------------------------
# PAGE 6: LEARN QUANTUM (BEGINNER-FRIENDLY)
# ---------------------------------------------------------------------------
def page_learn() -> None:
    render_hero_header(
        title="Learn Quantum Computing",
        subtitle=(
            "Simple, jargon-free explanations of the 7 quantum ideas behind this app — "
            "each with an everyday analogy and live Qiskit circuit diagrams."
        ),
        badge="Beginner Guide · 7 Core Concepts",
    )

    with st.expander("1. Classical vs. Quantum Computing — What's the difference?", expanded=True):
        col_a, col_b = st.columns(2)
        with col_a:
            render_info_card(
                "💻 Classical Computer",
                """
                <ul>
                    <li>Uses <strong>bits</strong>: strictly <code>0</code> or <code>1</code>.</li>
                    <li>Like a light switch that is either <strong>OFF</strong> or <strong>ON</strong>.</li>
                    <li>Random numbers usually come from predictable math formulas (PRNGs).</li>
                </ul>
                """,
            )
        with col_b:
            render_info_card(
                "⚛️ Quantum Computer",
                """
                <ul>
                    <li>Uses <strong>qubits</strong>, which can be in a blend of <code>|0⟩</code> and <code>|1⟩</code>.</li>
                    <li>Like a coin <strong>spinning in mid-air</strong> before it lands.</li>
                    <li>Measurement outcomes follow quantum probability (Born's rule).</li>
                </ul>
                """,
            )

    with st.expander("2. Qubit — The quantum version of a bit"):
        st.markdown(
            "A **qubit** is the basic building block of quantum information. "
            "Think of a regular coin lying flat on a table as a classical bit (`0` or `1`). "
            "A qubit can hold a mix of both `|0⟩` and `|1⟩` until we check it."
        )
        st.caption("📐 Math formula")
        st.latex(r"|\psi\rangle = \alpha|0\rangle + \beta|1\rangle, \quad |\alpha|^2 + |\beta|^2 = 1")
        st.caption("The squares of α and β give the chances of measuring 0 or 1.")

    with st.expander("3. Superposition — Being in both states at once"):
        st.markdown(
            "**Superposition** means a qubit exists in a blend of `|0⟩` and `|1⟩` at the same time "
            "before measurement. For a fair coin, both sides have an equal **50% chance**."
        )
        st.caption("📐 Math formula")
        st.latex(r"|+\rangle = \frac{1}{\sqrt{2}}|0\rangle + \frac{1}{\sqrt{2}}|1\rangle")
        st.caption("(1/√2)² = 0.5 → 50% Heads, 50% Tails.")

    with st.expander("4. Hadamard (H) Gate — The quantum coin-spinner"):
        st.markdown(
            "The **Hadamard gate (`H`)** takes a qubit starting at `|0⟩` and puts it into a "
            "perfect 50/50 superposition — just like flicking a coin into the air."
        )
        st.caption("📐 Matrix form")
        st.latex(r"H = \frac{1}{\sqrt{2}} \begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}")
        _display_circuit(build_coin_flip_circuit(add_measurement=False), show_ascii_expander=False)

    with st.expander("5. Quantum Measurement — Checking the answer"):
        st.markdown(
            "**Measurement** reads a qubit and gives us a normal classical bit (`0` or `1`) "
            "that a computer screen can show. In Qiskit, `qc.measure(0, 0)` records qubit `q0` "
            "into classical bit `c0`."
        )
        _display_circuit(build_coin_flip_circuit(add_measurement=True), show_ascii_expander=False)

    with st.expander("6. Measurement Collapse — Why every flip needs a fresh H gate"):
        st.markdown(
            "The instant you look at a qubit in superposition, it **collapses** to one solid result "
            "— either `0` or `1`. Once it lands, checking it again gives the same value. "
            "That is why every new coin flip applies a fresh **Hadamard gate** before measuring."
        )

    with st.expander("7. Quantum Random Number Generation (QRNG)"):
        st.markdown(
            f"""
            To generate an **$N$-bit random number**, we line up **$N$ qubits**, apply an `H` gate to
            each one, and measure them all together:

            - **1 qubit** → `0` or `1` (2 options)
            - **4 qubits** → `0000` to `1111` (16 options)
            - **32 qubits** → over **4.29 billion** options!

            *Note:* Real physical quantum randomness comes from quantum hardware (like photons or
            superconducting chips). This educational app runs on **Qiskit {BACKEND_STATUS.short_label}**
            (and `AerSimulator` where allowed by OS policy), simulating the exact quantum math locally.
            """
        )
        _display_circuit(build_random_bits_circuit(4), show_ascii_expander=False)


# ---------------------------------------------------------------------------
# Route selected page
# ---------------------------------------------------------------------------
PAGE_ROUTES: Dict[str, object] = {
    "🏠  Home Dashboard": page_home,
    "🪙  Quantum Coin Flip": page_coin_flip,
    "🔢  Random Bit Generator": page_random_bits,
    "🎲  Quantum Dice": page_quantum_dice,
    "📊  Statistics & Export": page_statistics,
    "🎓  Learn Quantum": page_learn,
}

PAGE_ROUTES[page]()
