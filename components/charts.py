"""Dark-themed Matplotlib charts and Qiskit circuit diagram renderers."""

from __future__ import annotations

from typing import List

import matplotlib

matplotlib.use("Agg")  # Safe non-interactive backend for Streamlit server
import matplotlib.pyplot as plt
import numpy as np
from qiskit import QuantumCircuit

# Palette matching the obsidian navy / royal violet dashboard theme
PANEL_COLOR = "#0F162D"
PANEL_ALT = "#0B1022"
PURPLE = "#8B5CF6"
VIOLET_BRIGHT = "#A78BFA"
BLUE = "#3B82F6"
CYAN = "#38BDF8"
EMERALD = "#34D399"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
GRID_COLOR = "#1E2949"
BORDER_COLOR = "#2A365C"

# Custom Qiskit mpl drawer palette matching the dashboard surface
DARK_CIRCUIT_STYLE = {
    "backgroundcolor": PANEL_COLOR,
    "linecolor": "#818CF8",
    "textcolor": "#F1F5F9",
    "gatetextcolor": "#FFFFFF",
    "subtextcolor": "#CBD5E1",
    "creglinecolor": "#38BDF8",
    "gatefacecolor": "#7C3AED",
    "barrierfacecolor": "#334155",
    "displaycolor": {
        "h": ("#7C3AED", "#FFFFFF"),
        "measure": ("#2563EB", "#FFFFFF"),
    },
    "fontsize": 12,
    "subfontsize": 9,
}


def _apply_dark_axes(ax: plt.Axes, fig: plt.Figure) -> None:
    """Style a Matplotlib figure/axes pair consistently for the dark theme."""
    fig.patch.set_facecolor(PANEL_COLOR)
    ax.set_facecolor(PANEL_COLOR)
    ax.tick_params(colors=TEXT_MUTED, labelsize=9.5, length=0, pad=7)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(BORDER_COLOR)
        ax.spines[spine].set_linewidth(0.9)
    ax.yaxis.grid(True, linestyle="-", linewidth=0.65, color=GRID_COLOR, alpha=0.85)
    ax.set_axisbelow(True)


def render_heads_tails_bar(heads: int, tails: int) -> plt.Figure:
    """Create a polished dark-themed Heads vs Tails count bar chart."""
    fig, ax = plt.subplots(figsize=(6.2, 3.8), dpi=130)
    _apply_dark_axes(ax, fig)

    labels = ["HEADS |0⟩", "TAILS |1⟩"]
    values = [heads, tails]
    colors = [PURPLE, BLUE]
    edge_colors = ["#C4B5FD", "#93C5FD"]

    bars = ax.bar(
        labels,
        values,
        color=colors,
        width=0.46,
        edgecolor=edge_colors,
        linewidth=1.1,
        zorder=3,
    )
    total = heads + tails
    max_val = max(values) if max(values) > 0 else 1
    ax.set_ylim(0, max_val * 1.28)

    for bar, count in zip(bars, values):
        pct = (count / total * 100.0) if total > 0 else 0.0
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max_val * 0.045,
            f"{count:,}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            color=TEXT_PRIMARY,
            fontsize=10.5,
            fontweight="bold",
        )

    ax.set_title(
        "Heads vs Tails Counts",
        color=TEXT_PRIMARY,
        fontsize=12,
        fontweight="bold",
        loc="left",
        pad=14,
    )
    ax.set_ylabel("Measured Shots", color=TEXT_MUTED, fontsize=9.5)
    fig.tight_layout(pad=1.3)
    return fig


def render_probability_distribution(heads: int, tails: int) -> plt.Figure:
    """Create an observed vs theoretical (50/50) probability distribution chart."""
    total = heads + tails
    obs_heads = (heads / total * 100.0) if total > 0 else 0.0
    obs_tails = (tails / total * 100.0) if total > 0 else 0.0

    fig, ax = plt.subplots(figsize=(6.2, 3.8), dpi=130)
    _apply_dark_axes(ax, fig)

    x = np.arange(2)
    width = 0.30

    observed = [obs_heads, obs_tails]
    theoretical = [50.0, 50.0]

    bars_obs = ax.bar(
        x - width / 2,
        observed,
        width,
        label="Observed %",
        color=PURPLE,
        edgecolor="#C4B5FD",
        linewidth=0.9,
        zorder=3,
    )
    bars_theo = ax.bar(
        x + width / 2,
        theoretical,
        width,
        label="Ideal 50%",
        color=CYAN,
        alpha=0.68,
        edgecolor="#BAE6FD",
        linewidth=0.9,
        zorder=3,
    )

    ax.axhline(50.0, color=EMERALD, linestyle="--", linewidth=1.2, alpha=0.85, zorder=2, label="50% Line")

    for bar in bars_obs:
        val = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + 1.8,
            f"{val:.1f}%",
            ha="center",
            va="bottom",
            color=TEXT_PRIMARY,
            fontsize=9.5,
            fontweight="bold",
        )

    for bar in bars_theo:
        val = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + 1.8,
            f"{val:.0f}%",
            ha="center",
            va="bottom",
            color=CYAN,
            fontsize=9.5,
        )

    ax.set_xticks(x)
    ax.set_xticklabels(["HEADS |0⟩", "TAILS |1⟩"], color=TEXT_PRIMARY, fontsize=10)
    ax.set_ylim(0, max(100.0, max(observed) + 18.0))
    ax.set_ylabel("Probability (%)", color=TEXT_MUTED, fontsize=9.5)
    ax.set_title(
        "Observed vs Theoretical Probability",
        color=TEXT_PRIMARY,
        fontsize=12,
        fontweight="bold",
        loc="left",
        pad=14,
    )
    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.14),
        ncol=3,
        frameon=False,
        labelcolor=TEXT_MUTED,
        fontsize=8.5,
    )
    fig.tight_layout(pad=1.3)
    return fig


def render_convergence_chart(outcomes: List[int]) -> plt.Figure:
    """Plot cumulative Heads % over shots to visualize the Law of Large Numbers."""
    fig, ax = plt.subplots(figsize=(9.5, 3.2), dpi=130)
    _apply_dark_axes(ax, fig)

    n = len(outcomes)
    if n == 0:
        ax.text(
            0.5,
            0.5,
            "Run coin flips to view probability convergence",
            ha="center",
            va="center",
            color=TEXT_MUTED,
            transform=ax.transAxes,
        )
        fig.tight_layout()
        return fig

    arr = np.asarray(outcomes, dtype=float)
    heads_indicator = (arr == 0.0).astype(float)
    steps = np.arange(1, n + 1)
    running_pct = (np.cumsum(heads_indicator) / steps) * 100.0

    # Downsample smoothly for huge series while preserving start and end points
    if n > 800:
        idx = np.linspace(0, n - 1, 800, dtype=int)
        steps_plot = steps[idx]
        pct_plot = running_pct[idx]
    else:
        steps_plot = steps
        pct_plot = running_pct

    ax.axhspan(45.0, 55.0, color=EMERALD, alpha=0.08, zorder=1, label="45% – 55% Band")
    ax.axhline(50.0, color=EMERALD, linestyle="--", linewidth=1.25, alpha=0.9, zorder=2, label="Ideal 50%")
    ax.plot(steps_plot, pct_plot, color=VIOLET_BRIGHT, linewidth=2.1, zorder=3, label="Running Heads %")
    ax.fill_between(steps_plot, 50.0, pct_plot, color=PURPLE, alpha=0.12, zorder=2)

    # Highlight final point
    ax.scatter([steps_plot[-1]], [pct_plot[-1]], color=CYAN, s=38, zorder=4, edgecolor=TEXT_PRIMARY, linewidth=0.8)
    ax.annotate(
        f"{pct_plot[-1]:.1f}%",
        xy=(steps_plot[-1], pct_plot[-1]),
        xytext=(-40 if n > 10 else 10, 10),
        textcoords="offset points",
        color=CYAN,
        fontsize=9,
        fontweight="bold",
    )

    ax.set_ylim(0, 100)
    ax.set_xlim(1, max(2, n))
    ax.set_xlabel("Cumulative Measurement Shots", color=TEXT_MUTED, fontsize=9.5)
    ax.set_ylabel("Heads Share (%)", color=TEXT_MUTED, fontsize=9.5)
    ax.set_title(
        "Probability Convergence Toward 50% (Law of Large Numbers)",
        color=TEXT_PRIMARY,
        fontsize=12,
        fontweight="bold",
        loc="left",
        pad=14,
    )
    ax.legend(
        loc="upper right",
        ncol=3,
        frameon=False,
        labelcolor=TEXT_MUTED,
        fontsize=8.5,
    )
    fig.tight_layout(pad=1.2)
    return fig


def render_dice_distribution(values: List[int]) -> plt.Figure:
    """Plot observed distribution for quantum dice rolls (1 to 6)."""
    counts = [values.count(face) for face in range(1, 7)]
    total = len(values)
    max_c = max(counts) if counts and max(counts) > 0 else 1
    expected = total / 6.0 if total > 0 else 0.0

    fig, ax = plt.subplots(figsize=(6.8, 3.6), dpi=130)
    _apply_dark_axes(ax, fig)

    faces = [f"{i}" for i in range(1, 7)]
    bar_colors = ["#8B5CF6", "#7C3AED", "#6366F1", "#3B82F6", "#0EA5E9", "#38BDF8"]
    bars = ax.bar(
        faces,
        counts,
        color=bar_colors,
        width=0.54,
        edgecolor="#C4B5FD",
        linewidth=0.6,
        zorder=3,
    )

    if total > 0:
        ax.axhline(
            expected,
            color=EMERALD,
            linestyle="--",
            linewidth=1.3,
            zorder=2,
            label=f"Ideal uniform ({expected:.1f} per face)",
        )
        ax.legend(frameon=False, labelcolor=TEXT_MUTED, fontsize=8.8, loc="upper right")

    ax.set_ylim(0, max(max_c, expected) * 1.32 + 0.5)
    for bar, c in zip(bars, counts):
        pct = (c / total * 100.0) if total > 0 else 0.0
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(max_c, expected) * 0.03 + 0.06,
            f"{c}\n({pct:.0f}%)",
            ha="center",
            va="bottom",
            color=TEXT_PRIMARY,
            fontsize=8.8,
            fontweight="bold",
        )

    ax.set_title(
        "Dice Face Frequency (1–6)",
        color=TEXT_PRIMARY,
        fontsize=12,
        fontweight="bold",
        loc="left",
        pad=12,
    )
    ax.set_xlabel("Die Face", color=TEXT_MUTED, fontsize=9.5)
    ax.set_ylabel("Rolls", color=TEXT_MUTED, fontsize=9.5)
    fig.tight_layout(pad=1.2)
    return fig


def render_circuit_figure(circuit: QuantumCircuit, fold: int = 24) -> plt.Figure:
    """Render a Qiskit QuantumCircuit as a styled dark-mode Matplotlib figure."""
    num_qubits = circuit.num_qubits
    if num_qubits <= 4:
        scale = 1.05
    elif num_qubits <= 8:
        scale = 0.85
    elif num_qubits <= 16:
        scale = 0.65
    else:
        scale = 0.48

    fig = circuit.draw(
        output="mpl",
        style=DARK_CIRCUIT_STYLE,
        fold=fold,
        scale=scale,
        initial_state=True,
    )
    fig.patch.set_facecolor(PANEL_COLOR)
    return fig
