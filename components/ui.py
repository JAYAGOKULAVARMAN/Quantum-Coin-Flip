"""Premium dark navy & royal violet UI components for the Streamlit dashboard."""

from __future__ import annotations

from typing import List, Optional

import streamlit as st


def _strip_html(html: str) -> str:
    """Remove leading indentation per line so Markdown never parses HTML as code."""
    return "\n".join(line.strip() for line in html.splitlines() if line.strip())


def inject_custom_css() -> None:
    """Inject modern obsidian navy / purple product design CSS into Streamlit."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

        :root {
            --bg-void: #060914;
            --bg-surface: rgba(15, 22, 45, 0.80);
            --bg-surface-solid: #0F162D;
            --bg-elevated: rgba(22, 31, 61, 0.88);
            --border-subtle: rgba(148, 163, 184, 0.14);
            --border-violet: rgba(139, 92, 246, 0.36);
            --violet: #8B5CF6;
            --violet-bright: #A78BFA;
            --blue: #3B82F6;
            --cyan: #38BDF8;
            --emerald: #34D399;
            --amber: #FBBF24;
            --text-primary: #F8FAFC;
            --text-secondary: #CBD5E1;
            --text-muted: #94A3B8;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: var(--text-primary);
        }

        h1, h2, h3, .hero-title, .brand-name, .kpi-value {
            font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
        }

        code, pre, .mono {
            font-family: 'JetBrains Mono', monospace;
        }

        /* Deep atmospheric background */
        .stApp {
            background:
                radial-gradient(ellipse 60% 45% at 12% 4%, rgba(124, 58, 237, 0.16), transparent 60%),
                radial-gradient(ellipse 55% 42% at 88% 8%, rgba(37, 99, 235, 0.14), transparent 58%),
                radial-gradient(ellipse 65% 45% at 50% 100%, rgba(49, 46, 129, 0.16), transparent 60%),
                linear-gradient(170deg, #060914 0%, #090E1E 52%, #0C0A1E 100%);
        }

        /* Subtle top header cleanup while keeping sidebar toggle accessible */
        header[data-testid="stHeader"] {
            background: transparent;
            backdrop-filter: blur(8px);
        }
        div[data-testid="stDecoration"] {
            background: linear-gradient(90deg, #7C3AED 0%, #3B82F6 50%, #38BDF8 100%);
            height: 2px;
        }

        /* Main container spacing */
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 3rem;
            max-width: 1280px;
        }

        /* ----------------------------------------------------------------
           Sidebar Navigation (SaaS pill style)
        ---------------------------------------------------------------- */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #090E1F 0%, #0D1128 55%, #110D28 100%);
            border-right: 1px solid rgba(139, 92, 246, 0.18);
        }

        section[data-testid="stSidebar"] > div {
            padding-top: 1.1rem;
        }

        .sidebar-brand {
            display: flex;
            align-items: center;
            gap: 0.72rem;
            padding: 0.35rem 0.25rem 0.85rem 0.25rem;
            border-bottom: 1px solid var(--border-subtle);
            margin-bottom: 0.9rem;
        }

        .brand-logo {
            width: 40px;
            height: 40px;
            border-radius: 12px;
            background: linear-gradient(135deg, #7C3AED 0%, #2563EB 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            box-shadow: 0 6px 18px rgba(124, 58, 237, 0.42);
            flex-shrink: 0;
        }

        .brand-name {
            font-size: 1.08rem;
            font-weight: 800;
            color: #F8FAFC;
            letter-spacing: -0.02em;
            line-height: 1.15;
        }

        .brand-tag {
            font-size: 0.72rem;
            color: #94A3B8;
            font-weight: 500;
            margin-top: 0.08rem;
        }

        section[data-testid="stSidebar"] .stRadio > label {
            color: #64748B !important;
            font-size: 0.7rem !important;
            font-weight: 700 !important;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            margin-bottom: 0.35rem;
        }

        /* Hide default circular radio dots for clean SaaS nav links */
        section[data-testid="stSidebar"] div[role="radiogroup"] {
            gap: 0.26rem;
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] label {
            padding: 0.56rem 0.8rem !important;
            border-radius: 11px !important;
            margin: 0 !important;
            border: 1px solid transparent !important;
            background: transparent;
            transition: all 0.16s ease !important;
            cursor: pointer;
            width: 100%;
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
            display: none !important;
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] label p {
            font-size: 0.89rem !important;
            font-weight: 500 !important;
            color: #CBD5E1 !important;
            margin: 0 !important;
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            background: rgba(139, 92, 246, 0.11) !important;
            border-color: rgba(139, 92, 246, 0.24) !important;
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
            background: linear-gradient(90deg, rgba(124, 58, 237, 0.28) 0%, rgba(59, 130, 246, 0.18) 100%) !important;
            border: 1px solid rgba(139, 92, 246, 0.48) !important;
            box-shadow: 0 4px 16px rgba(124, 58, 237, 0.18);
        }

        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }

        /* Sidebar stats strip & backend badge */
        .sidebar-stats-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.45rem;
            margin: 0.65rem 0 0.75rem 0;
        }

        .sidebar-stat-chip {
            background: rgba(15, 22, 45, 0.85);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 0.5rem 0.35rem;
            text-align: center;
        }

        .sidebar-stat-num {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 0.96rem;
            font-weight: 800;
            color: #F8FAFC;
            font-variant-numeric: tabular-nums;
        }

        .sidebar-stat-lbl {
            font-size: 0.64rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #94A3B8;
            margin-top: 0.1rem;
        }

        .sidebar-note {
            background: rgba(15, 22, 45, 0.78);
            border: 1px solid rgba(139, 92, 246, 0.22);
            border-radius: 12px;
            padding: 0.78rem 0.88rem;
            font-size: 0.76rem;
            color: #CBD5E1;
            line-height: 1.48;
            margin-top: 0.65rem;
        }

        .status-row {
            display: flex;
            align-items: center;
            gap: 0.42rem;
            font-weight: 700;
            color: #F1F5F9;
            margin-bottom: 0.35rem;
            font-size: 0.77rem;
        }

        @keyframes pulseDot {
            0%, 100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.65); }
            50% { box-shadow: 0 0 0 5px rgba(52, 211, 153, 0); }
        }

        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #34D399;
            display: inline-block;
            animation: pulseDot 2.4s ease-in-out infinite;
            flex-shrink: 0;
        }

        .status-fallback {
            display: inline-block;
            margin-top: 0.45rem;
            padding: 0.32rem 0.5rem;
            border-radius: 8px;
            background: rgba(251, 191, 36, 0.1);
            border: 1px solid rgba(251, 191, 36, 0.28);
            color: #FCD34D;
            font-size: 0.71rem;
            line-height: 1.38;
        }

        /* ----------------------------------------------------------------
           Hero Banner
        ---------------------------------------------------------------- */
        .hero-card {
            background:
                radial-gradient(circle at 92% 18%, rgba(56, 189, 248, 0.18), transparent 45%),
                radial-gradient(circle at 10% 85%, rgba(139, 92, 246, 0.22), transparent 50%),
                linear-gradient(135deg, rgba(16, 23, 49, 0.94) 0%, rgba(28, 20, 62, 0.94) 100%);
            border: 1px solid rgba(139, 92, 246, 0.32);
            border-radius: 20px;
            padding: 1.85rem 2.15rem;
            margin-bottom: 1.35rem;
            box-shadow: 0 18px 44px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.06);
            position: relative;
            overflow: hidden;
        }

        .hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.42rem;
            background: rgba(139, 92, 246, 0.16);
            border: 1px solid rgba(167, 139, 250, 0.38);
            color: #DDD6FE;
            padding: 0.26rem 0.8rem;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            margin-bottom: 0.82rem;
        }

        .hero-title {
            font-size: 2.08rem;
            font-weight: 800;
            letter-spacing: -0.025em;
            margin: 0 0 0.5rem 0;
            background: linear-gradient(92deg, #FFFFFF 0%, #DDD6FE 50%, #93C5FD 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            line-height: 1.18;
        }

        .hero-subtitle {
            color: #CBD5E1;
            font-size: 0.98rem;
            line-height: 1.58;
            margin: 0;
            max-width: 780px;
        }

        /* Section Eyebrow Label */
        .section-label {
            font-size: 0.73rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            color: #A78BFA;
            margin: 0.9rem 0 0.45rem 0;
        }

        /* ----------------------------------------------------------------
           KPI Metric Cards
        ---------------------------------------------------------------- */
        .kpi-card {
            background: var(--bg-surface);
            backdrop-filter: blur(12px);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            padding: 1.08rem 1.18rem;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.04);
            transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
            height: 100%;
            min-width: 0;
            position: relative;
            overflow: hidden;
        }

        .kpi-card:hover {
            transform: translateY(-2px);
            border-color: rgba(139, 92, 246, 0.45);
            box-shadow: 0 14px 32px rgba(0, 0, 0, 0.36);
        }

        .kpi-accent-purple { border-top: 2px solid #8B5CF6; }
        .kpi-accent-blue { border-top: 2px solid #3B82F6; }
        .kpi-accent-cyan { border-top: 2px solid #38BDF8; }
        .kpi-accent-emerald { border-top: 2px solid #34D399; }

        .kpi-label {
            color: #94A3B8;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-bottom: 0.38rem;
            overflow-wrap: break-word;
            word-break: normal;
        }

        .kpi-value {
            color: #F8FAFC;
            font-size: 1.56rem;
            font-weight: 800;
            line-height: 1.18;
            margin-bottom: 0.22rem;
            font-variant-numeric: tabular-nums;
            overflow-wrap: break-word;
            word-break: normal;
        }

        .kpi-sub {
            color: #94A3B8;
            font-size: 0.78rem;
            line-height: 1.32;
        }

        /* ----------------------------------------------------------------
           Info & Feature Cards
        ---------------------------------------------------------------- */
        .info-card {
            background: var(--bg-surface);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(139, 92, 246, 0.20);
            border-radius: 16px;
            padding: 1.35rem 1.48rem;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.26), inset 0 1px 0 rgba(255, 255, 255, 0.04);
            margin-bottom: 0.9rem;
            height: 100%;
        }

        .info-card h3 {
            color: #F1F5F9;
            font-size: 1.04rem;
            font-weight: 700;
            margin: 0 0 0.52rem 0;
            letter-spacing: -0.01em;
        }

        .info-card p, .info-card li {
            color: #CBD5E1;
            font-size: 0.9rem;
            line-height: 1.6;
        }

        .info-card ul {
            margin: 0.35rem 0 0 0;
            padding-left: 1.15rem;
        }

        .info-card li {
            margin-bottom: 0.28rem;
        }

        .feature-card {
            background: linear-gradient(155deg, rgba(16, 23, 48, 0.9) 0%, rgba(22, 18, 52, 0.85) 100%);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            padding: 1.25rem 1.35rem;
            height: 100%;
            transition: transform 0.18s ease, border-color 0.18s ease;
        }

        .feature-card:hover {
            transform: translateY(-2px);
            border-color: rgba(139, 92, 246, 0.44);
        }

        .feature-step {
            display: inline-block;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.68rem;
            font-weight: 700;
            color: #A78BFA;
            background: rgba(139, 92, 246, 0.14);
            border: 1px solid rgba(139, 92, 246, 0.3);
            border-radius: 999px;
            padding: 0.14rem 0.55rem;
            margin-bottom: 0.55rem;
        }

        .feature-title {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.02rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 0.38rem;
        }

        .feature-desc {
            font-size: 0.86rem;
            color: #94A3B8;
            line-height: 1.52;
            margin: 0;
        }

        /* ----------------------------------------------------------------
           Large Animated 3D Quantum Coin
        ---------------------------------------------------------------- */
        .coin-stage {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 1.45rem 0 1.05rem 0;
            perspective: 900px;
            position: relative;
        }

        .coin-orbit-wrap {
            position: relative;
            width: 264px;
            height: 264px;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        @keyframes orbitSpin {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }

        .coin-orbit-svg {
            position: absolute;
            inset: 0;
            width: 100%;
            height: 100%;
            animation: orbitSpin 18s linear infinite;
            pointer-events: none;
        }

        @keyframes quantumFlipIn {
            0% { transform: rotateY(720deg) scale(0.72); opacity: 0.55; }
            65% { transform: rotateY(-18deg) scale(1.06); opacity: 1; }
            100% { transform: rotateY(0deg) scale(1); opacity: 1; }
        }

        @keyframes idleGlow {
            0%, 100% { filter: drop-shadow(0 0 22px rgba(139, 92, 246, 0.35)); }
            50% { filter: drop-shadow(0 0 38px rgba(56, 189, 248, 0.48)); }
        }

        .coin-disc {
            width: 214px;
            height: 214px;
            border-radius: 50%;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            position: relative;
            transform-style: preserve-3d;
            border: 4px solid rgba(255, 255, 255, 0.28);
        }

        .coin-disc::before {
            content: "";
            position: absolute;
            inset: 10px;
            border-radius: 50%;
            border: 1.5px dashed rgba(255, 255, 255, 0.36);
            pointer-events: none;
        }

        .coin-animate {
            animation: quantumFlipIn 0.85s cubic-bezier(0.22, 1, 0.36, 1) forwards;
        }

        .coin-idle-anim {
            animation: idleGlow 3.6s ease-in-out infinite;
        }

        .coin-heads {
            background:
                radial-gradient(circle at 28% 24%, #E9D5FF 0%, #A78BFA 24%, #7C3AED 58%, #3B0764 100%);
            box-shadow:
                0 0 48px rgba(139, 92, 246, 0.56),
                0 18px 40px rgba(0, 0, 0, 0.52),
                inset 0 6px 22px rgba(255, 255, 255, 0.38);
        }

        .coin-tails {
            background:
                radial-gradient(circle at 28% 24%, #E0F2FE 0%, #60A5FA 26%, #2563EB 60%, #172554 100%);
            box-shadow:
                0 0 48px rgba(59, 130, 246, 0.56),
                0 18px 40px rgba(0, 0, 0, 0.52),
                inset 0 6px 22px rgba(255, 255, 255, 0.38);
        }

        .coin-idle {
            background:
                radial-gradient(circle at 30% 25%, #64748B 0%, #334155 45%, #0F172A 100%);
            box-shadow:
                0 0 32px rgba(139, 92, 246, 0.28),
                0 14px 30px rgba(0, 0, 0, 0.48),
                inset 0 4px 16px rgba(255, 255, 255, 0.16);
        }

        .coin-symbol {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 4.3rem;
            font-weight: 800;
            color: #FFFFFF;
            line-height: 0.98;
            text-shadow: 0 4px 16px rgba(0, 0, 0, 0.38);
        }

        .coin-label {
            font-size: 0.96rem;
            font-weight: 800;
            letter-spacing: 0.16em;
            color: rgba(255, 255, 255, 0.95);
            margin-top: 0.38rem;
        }

        .coin-ket {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.82rem;
            color: rgba(255, 255, 255, 0.86);
            margin-top: 0.18rem;
        }

        .result-pill {
            margin-top: 0.85rem;
            padding: 0.36rem 1.05rem;
            border-radius: 999px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.82rem;
            font-weight: 700;
            letter-spacing: 0.04em;
        }

        .result-pill-heads {
            background: rgba(139, 92, 246, 0.18);
            border: 1px solid rgba(167, 139, 250, 0.5);
            color: #DDD6FE;
        }

        .result-pill-tails {
            background: rgba(59, 130, 246, 0.18);
            border: 1px solid rgba(96, 165, 250, 0.5);
            color: #BFDBFE;
        }

        .result-pill-idle {
            background: rgba(148, 163, 184, 0.12);
            border: 1px solid rgba(148, 163, 184, 0.28);
            color: #CBD5E1;
        }

        /* Recent flip history pills */
        .pill-strip {
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 0.35rem;
            margin-top: 0.7rem;
        }

        .flip-pill {
            width: 28px;
            height: 28px;
            border-radius: 50%;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.74rem;
            font-weight: 700;
        }

        .flip-pill-h {
            background: rgba(139, 92, 246, 0.26);
            border: 1px solid rgba(167, 139, 250, 0.55);
            color: #EDE9FE;
        }

        .flip-pill-t {
            background: rgba(59, 130, 246, 0.24);
            border: 1px solid rgba(96, 165, 250, 0.55);
            color: #DBEAFE;
        }

        /* ----------------------------------------------------------------
           Bitstring Vault & Glowing Bit Tiles
        ---------------------------------------------------------------- */
        .bitstring-box {
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.55rem;
            font-weight: 700;
            letter-spacing: 0.13em;
            color: #F5F3FF;
            background:
                radial-gradient(circle at 50% 0%, rgba(139, 92, 246, 0.16), transparent 65%),
                rgba(8, 12, 28, 0.96);
            border: 1px solid rgba(139, 92, 246, 0.48);
            border-radius: 16px;
            padding: 1.3rem 1.5rem;
            text-align: center;
            word-break: break-all;
            box-shadow: inset 0 2px 14px rgba(0, 0, 0, 0.5), 0 8px 26px rgba(124, 58, 237, 0.16);
            margin: 0.45rem 0 0.95rem 0;
        }

        .bit-tiles-wrap {
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 0.42rem;
            margin: 0.25rem 0 1.15rem 0;
        }

        .bit-nibble {
            display: inline-flex;
            gap: 0.24rem;
            padding: 0.28rem 0.36rem;
            border-radius: 10px;
            background: rgba(15, 22, 45, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.14);
        }

        .bit-tile {
            width: 26px;
            height: 28px;
            border-radius: 7px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.8rem;
            font-weight: 700;
        }

        .bit-one {
            background: linear-gradient(145deg, #8B5CF6, #3B82F6);
            color: #FFFFFF;
            box-shadow: 0 2px 10px rgba(139, 92, 246, 0.45);
        }

        .bit-zero {
            background: rgba(30, 41, 69, 0.85);
            color: #94A3B8;
            border: 1px solid rgba(148, 163, 184, 0.16);
        }

        /* ----------------------------------------------------------------
           Virtual Quantum Die
        ---------------------------------------------------------------- */
        .dice-stage {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 1.2rem 0 0.95rem 0;
        }

        .dice-caption {
            margin-top: 0.8rem;
            color: #CBD5E1;
            font-size: 0.88rem;
            font-weight: 600;
            text-align: center;
        }

        /* ----------------------------------------------------------------
           Buttons, Tabs, Expanders & Inputs
        ---------------------------------------------------------------- */
        .stButton > button[kind="primary"] {
            background: linear-gradient(95deg, #7C3AED 0%, #3B82F6 100%);
            border: 1px solid rgba(196, 181, 253, 0.35);
            border-radius: 12px;
            color: #FFFFFF;
            font-weight: 700;
            padding: 0.65rem 1.05rem;
            font-size: 0.94rem;
            box-shadow: 0 8px 24px rgba(124, 58, 237, 0.40);
            transition: all 0.18s ease;
        }

        .stButton > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 12px 28px rgba(59, 130, 246, 0.48);
            border-color: rgba(255, 255, 255, 0.55);
        }

        .stButton > button, .stDownloadButton > button {
            border-radius: 12px;
            font-weight: 600;
            padding: 0.58rem 0.95rem;
            font-size: 0.9rem;
            border: 1px solid rgba(148, 163, 184, 0.22);
            background: rgba(15, 22, 45, 0.86);
            color: #F1F5F9;
            white-space: normal;
            line-height: 1.25;
            transition: all 0.16s ease;
        }

        .stButton > button:hover, .stDownloadButton > button:hover {
            border-color: rgba(139, 92, 246, 0.55);
            background: rgba(30, 41, 78, 0.92);
        }

        .stButton > button p, .stDownloadButton > button p {
            white-space: normal;
            overflow: visible;
            text-overflow: clip;
        }

        /* Tabs */
        div[data-baseweb="tab-list"] {
            gap: 0.5rem;
            border-bottom: 1px solid var(--border-subtle);
        }

        button[data-baseweb="tab"] {
            font-weight: 600;
            color: #94A3B8;
            padding: 0.58rem 0.95rem;
            border-radius: 10px 10px 0 0;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            color: #FFFFFF !important;
            background: rgba(139, 92, 246, 0.12);
        }

        /* Expanders */
        div[data-testid="stExpander"] {
            background: rgba(15, 22, 45, 0.76);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 14px;
            margin-bottom: 0.65rem;
            overflow: hidden;
        }

        div[data-testid="stExpander"] details summary {
            padding: 0.8rem 1rem;
            font-weight: 600;
            color: #F1F5F9;
        }

        /* Code blocks */
        pre {
            border-radius: 12px !important;
            border: 1px solid rgba(139, 92, 246, 0.25) !important;
            background: #080C1C !important;
        }

        /* Responsive adjustments */
        @media (max-width: 900px) {
            .hero-card { padding: 1.35rem 1.4rem; }
            .hero-title { font-size: 1.62rem; }
            .coin-orbit-wrap { width: 222px; height: 222px; }
            .coin-disc { width: 178px; height: 178px; }
            .coin-symbol { font-size: 3.4rem; }
            .bitstring-box { font-size: 1.18rem; padding: 1rem; }
        }

        @media (max-width: 600px) {
            .hero-title { font-size: 1.42rem; }
            .kpi-value { font-size: 1.32rem; }
            .bit-tile { width: 22px; height: 24px; font-size: 0.72rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand() -> None:
    """Render branded logo header inside the sidebar."""
    st.markdown(
        _strip_html(
            """
            <div class="sidebar-brand">
                <div class="brand-logo">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="12" cy="12" r="2.3" fill="#FFFFFF"/>
                        <ellipse cx="12" cy="12" rx="9.5" ry="4.2" stroke="#E9D5FF" stroke-width="1.6"/>
                        <ellipse cx="12" cy="12" rx="9.5" ry="4.2" transform="rotate(60 12 12)" stroke="#BAE6FD" stroke-width="1.6"/>
                        <ellipse cx="12" cy="12" rx="9.5" ry="4.2" transform="rotate(120 12 12)" stroke="#C4B5FD" stroke-width="1.6"/>
                    </svg>
                </div>
                <div>
                    <div class="brand-name">Quantum Lab</div>
                    <div class="brand-tag">QRNG &amp; Coin Flip Suite</div>
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_section_label(text: str) -> None:
    """Render a subtle uppercase eyebrow heading."""
    st.markdown(f'<div class="section-label">{text}</div>', unsafe_allow_html=True)


def render_hero_header(title: str, subtitle: str, badge: str = "IBM Qiskit • Simulator") -> None:
    """Render a styled gradient hero banner."""
    st.markdown(
        _strip_html(
            f"""
            <div class="hero-card">
                <div class="hero-badge"><span class="status-dot"></span>{badge}</div>
                <h1 class="hero-title">{title}</h1>
                <p class="hero-subtitle">{subtitle}</p>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_metric_card(
    label: str,
    value: str,
    subtext: str = "",
    accent: str = "purple",
) -> None:
    """Render a rounded KPI metric card with colored top accent."""
    accent_class = f"kpi-accent-{accent}" if accent in {"purple", "blue", "cyan", "emerald"} else "kpi-accent-purple"
    sub_html = f'<div class="kpi-sub">{subtext}</div>' if subtext else ""
    st.markdown(
        _strip_html(
            f"""
            <div class="kpi-card {accent_class}">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
                {sub_html}
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_info_card(title: str, body_html: str) -> None:
    """Render a dark glassmorphic information card."""
    clean_body = _strip_html(body_html)
    st.markdown(
        _strip_html(
            f"""
            <div class="info-card">
                <h3>{title}</h3>
                {clean_body}
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_feature_card(step_tag: str, title: str, description: str) -> None:
    """Render a concise step/feature highlight card for the Home Dashboard."""
    st.markdown(
        _strip_html(
            f"""
            <div class="feature-card">
                <div class="feature-step">{step_tag}</div>
                <div class="feature-title">{title}</div>
                <p class="feature-desc">{description}</p>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_virtual_coin(
    label: Optional[str] = None,
    bit: Optional[int] = None,
    flip_key: int = 0,
) -> None:
    """Display the large animated 3D virtual quantum coin with orbiting ring."""
    if label == "HEADS" and bit == 0:
        css_class = "coin-heads coin-animate"
        symbol = "H"
        text = "HEADS"
        ket = "Measured |0⟩"
        pill_cls = "result-pill-heads"
        pill_txt = "RESULT · HEADS (0)"
        ring_color = "#A78BFA"
    elif label == "TAILS" and bit == 1:
        css_class = "coin-tails coin-animate"
        symbol = "T"
        text = "TAILS"
        ket = "Measured |1⟩"
        pill_cls = "result-pill-tails"
        pill_txt = "RESULT · TAILS (1)"
        ring_color = "#60A5FA"
    else:
        css_class = "coin-idle coin-idle-anim"
        symbol = "?"
        text = "READY"
        ket = "(|0⟩ + |1⟩) / √2"
        pill_cls = "result-pill-idle"
        pill_txt = "SUPERPOSITION · READY TO FLIP"
        ring_color = "#818CF8"

    # Unique data-flip attribute encourages smooth CSS animation replay on each flip
    st.markdown(
        _strip_html(
            f"""
            <div class="coin-stage" data-flip-id="{flip_key}">
                <div class="coin-orbit-wrap">
                    <svg class="coin-orbit-svg" viewBox="0 0 264 264" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="132" cy="132" r="124" stroke="{ring_color}" stroke-opacity="0.32" stroke-width="1.5" stroke-dasharray="6 10"/>
                        <circle cx="132" cy="8" r="4.5" fill="{ring_color}"/>
                        <circle cx="132" cy="256" r="3.5" fill="#38BDF8" fill-opacity="0.85"/>
                    </svg>
                    <div class="coin-disc {css_class}">
                        <div class="coin-symbol">{symbol}</div>
                        <div class="coin-label">{text}</div>
                        <div class="coin-ket">{ket}</div>
                    </div>
                </div>
                <div class="result-pill {pill_cls}">{pill_txt}</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_flip_history_pills(recent_bits: List[int]) -> None:
    """Render compact circular H/T pills for recent single coin flips."""
    if not recent_bits:
        return
    pills = "".join(
        f'<span class="flip-pill {"flip-pill-h" if b == 0 else "flip-pill-t"}" title="{"HEADS (0)" if b == 0 else "TAILS (1)"}">{"H" if b == 0 else "T"}</span>'
        for b in recent_bits
    )
    st.markdown(
        _strip_html(
            f"""
            <div style="text-align:center; margin-top:0.55rem;">
                <div style="font-size:0.7rem; color:#94A3B8; text-transform:uppercase; letter-spacing:0.08em; font-weight:700;">Recent Flips</div>
                <div class="pill-strip">{pills}</div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_bit_tiles(bitstring: str) -> None:
    """Render glowing LED-style binary bit tiles grouped into 4-bit nibbles."""
    chunks = [bitstring[i : i + 4] for i in range(0, len(bitstring), 4)]
    groups_html = []
    for chunk in chunks:
        tiles = "".join(
            f'<span class="bit-tile {"bit-one" if ch == "1" else "bit-zero"}">{ch}</span>'
            for ch in chunk
        )
        groups_html.append(f'<div class="bit-nibble">{tiles}</div>')
    st.markdown(
        f'<div class="bit-tiles-wrap">{"".join(groups_html)}</div>',
        unsafe_allow_html=True,
    )


def render_virtual_dice(value: Optional[int] = None, raw_bitstring: Optional[str] = None) -> None:
    """Render a crisp glowing SVG 6-sided quantum die face."""
    pip_positions = {
        1: [(50, 50)],
        2: [(28, 28), (72, 72)],
        3: [(28, 28), (50, 50), (72, 72)],
        4: [(28, 28), (72, 28), (28, 72), (72, 72)],
        5: [(28, 28), (72, 28), (50, 50), (28, 72), (72, 72)],
        6: [(28, 25), (72, 25), (28, 50), (72, 50), (28, 75), (72, 75)],
    }

    if value in pip_positions:
        pips_svg = "".join(
            f'<circle cx="{cx}" cy="{cy}" r="8.8" fill="#FFFFFF" />'
            for cx, cy in pip_positions[value]
        )
        caption = f'<span class="result-pill result-pill-heads">ROLLED {value} &nbsp;·&nbsp; {raw_bitstring}</span>'
    else:
        pips_svg = '<text x="50" y="62" font-size="38" font-weight="800" text-anchor="middle" fill="#F8FAFC">?</text>'
        caption = '<span class="result-pill result-pill-idle">3 QUBITS · READY TO ROLL</span>'

    svg = _strip_html(
        f"""
        <div class="dice-stage">
            <svg width="176" height="176" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg"
                 style="filter: drop-shadow(0 16px 32px rgba(124, 58, 237, 0.45));">
                <defs>
                    <linearGradient id="diceGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stop-color="#A78BFA"/>
                        <stop offset="45%" stop-color="#7C3AED"/>
                        <stop offset="100%" stop-color="#2563EB"/>
                    </linearGradient>
                </defs>
                <rect x="4" y="4" width="92" height="92" rx="20" ry="20"
                      fill="url(#diceGrad)" stroke="#DDD6FE" stroke-width="2.2"/>
                <rect x="10" y="10" width="80" height="80" rx="15" ry="15"
                      fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="1"/>
                {pips_svg}
            </svg>
            <div class="dice-caption">{caption}</div>
        </div>
        """
    )
    st.markdown(svg, unsafe_allow_html=True)
