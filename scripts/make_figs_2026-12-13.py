#!/usr/bin/env python3
"""Figures for "Gufo 0.42 vs Strata 0.2.30 on Ryzen AI Max+ 395 (Linux)".
All numbers come from data/results-2026-12-13.md."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.ticker
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

GUFO, OFF, EXACT, FAST = "#ee7fac", "#257de0", "#f47230", "#00b894"
INK, SUB, GRID = "#191919", "#666666", "#e4e4e4"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs", "2026-12-13")
os.makedirs(OUT, exist_ok=True)

FORMS = ["Strata\nGGUF (UD-Q4_K_XL)", "Strata\nCompact", "Strata\nBalanced", "Strata\nUltra"]


def style(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#bdbdbd")
    ax.tick_params(axis="both", length=0, labelsize=11, colors=INK)
    ax.yaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)


def grouped(fname, title, ylabel, gufo, vals, ymax, fmt, note):
    """vals: [(off, exact, fast)] for the 4 Strata forms."""
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=150)
    w = 0.25
    ax.bar(0, gufo, width=0.42, color=GUFO, edgecolor="white", linewidth=2)
    ax.text(0, gufo + ymax * 0.012, fmt(gufo), ha="center", va="bottom", fontsize=11, color=INK, fontweight="bold")
    for i, (o, e, f) in enumerate(vals, start=1):
        for dx, v, c, h in ((-w, o, OFF, None), (0, e, EXACT, None), (w, f, FAST, "///")):
            ax.bar(i + dx, v, width=w, color=c, edgecolor="white", linewidth=2, hatch=h)
            ax.text(i + dx, v + ymax * 0.012, fmt(v), ha="center", va="bottom", fontsize=9.5, color=INK)
    ax.set_xticks(range(5))
    ax.set_xticklabels(["Gufo 0.42.0\nGGUF (UD-Q4_K_XL)"] + FORMS)
    ax.set_ylim(0, ymax)
    ax.set_ylabel(ylabel, fontsize=11, color=SUB)
    ax.set_title(title, fontsize=14, color=INK, loc="left", pad=34)
    style(ax)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.legend(handles=[Patch(facecolor=GUFO, label="Gufo"),
                       Patch(facecolor=OFF, label="Strata, optimization off"),
                       Patch(facecolor=EXACT, label="Strata EXACT (same output as off)"),
                       Patch(facecolor=FAST, hatch="///", edgecolor="white", label="Strata FAST (output changes)")],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, frameon=False, fontsize=10, handlelength=1.4,
              columnspacing=1.4)
    fig.text(0.01, 0.01, note, fontsize=9, color=SUB, ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(os.path.join(OUT, fname))
    plt.close(fig)


# Figure 1: token generation at c=1 (first run where measured twice)
grouped("fig1_decode_c1.png",
        "Token generation speed (one request at a time, c=1)",
        "Output tok/s",
        82.90,
        [(60.72, 58.45, 62.92), (58.30, 63.38, 71.73), (49.88, 59.62, 65.34), (48.97, 58.13, 63.93)],
        96, lambda v: f"{v:.1f}",
        "Ryzen AI Max+ 395 (GMKtec EVO-X2), Qwen4-35B-A3B, context 262K, KV fp16, thinking off, 200 ShareGPT prompts. Strata GGUF with all experts in VRAM.")

# Figure 2: prompt processing, ~3K tokens, median of 3
grouped("fig2_prefill.png",
        "Prompt processing speed (~3K-token input)",
        "Input tok/s",
        3183,
        [(741, 745, 1536), (751, 811, 1721), (554, 786, 1679), (543, 787, 1680)],
        3700, lambda v: f"{v:,.0f}",
        "Same conditions as Figure 1. Median of 3 runs. ~13K and ~59K-token inputs show the same pattern (see the table).")

# Figure 3: JamC-QA, all 2,309 questions
fig, ax = plt.subplots(figsize=(11, 4.6), dpi=150)
rows = [("Gufo 0.42.0\nGGUF", 53.44, None, None),
        ("Strata\nGGUF", 54.01, 54.01, 54.05),
        ("Strata\nCompact", 53.01, None, 52.58),
        ("Strata\nBalanced", 54.53, None, 55.26),
        ("Strata\nUltra", 54.92, None, 55.09)]
ax.axvspan(54.01 - 1.0, 54.01 + 1.0, color="#f2f2f2", zorder=0)
ax.text(53.01 + 0.03, -0.45, "Gray band: Strata GGUF (off) ±1.0 point", fontsize=9, color=SUB, va="center", ha="left")
for y, (name, off, ex, fa) in enumerate(rows):
    yy = len(rows) - 1 - y
    if name.startswith("Gufo"):
        ax.plot(off, yy, "o", ms=11, color=GUFO, mec="white", mew=2)
        ax.text(off + 0.09, yy, f"{off:.2f}", ha="left", va="center", fontsize=9.5, color=INK)
        continue
    pts = [(off, OFF, "o", 0.0)]
    if ex is not None:
        pts.append((ex, EXACT, "s", -0.3))
    pts.append((fa, FAST, "D", 0.3 if ex is not None else 0.0))
    for v, c, m, dy in pts:
        ax.plot(v, yy + dy, m, ms=10 if m != "o" else 11, color=c, mec="white", mew=2)
    # labels: split close values above/below
    if ex is not None:
        ax.text(off - 0.09, yy - 0.15, f"off / EXACT {off:.2f}", ha="right", va="center", fontsize=9.5, color=INK)
        ax.text(fa + 0.09, yy + 0.3, f"FAST {fa:.2f}", ha="left", va="center", fontsize=9.5, color=INK)
    else:
        lo, hi = (off, fa) if off < fa else (fa, off)
        ax.text(lo - 0.09, yy, f"{'off' if lo == off else 'FAST'} {lo:.2f}", ha="right", va="center", fontsize=9.5, color=INK)
        ax.text(hi + 0.09, yy, f"{'off' if hi == off else 'FAST'} {hi:.2f}", ha="left", va="center", fontsize=9.5, color=INK)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([r[0] for r in rows][::-1])
ax.set_xlim(51.5, 56.5)
ax.set_ylim(-0.7, len(rows) - 0.4)
ax.set_xlabel("JamC-QA accuracy (%) — x-axis shows 51.5–56.5% only", fontsize=10.5, color=SUB)
ax.set_title("Japanese knowledge QA (JamC-QA, 2,309 questions, thinking off)", fontsize=14, color=INK, loc="left", pad=30)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#bdbdbd")
ax.tick_params(axis="both", length=0, labelsize=11, colors=INK)
ax.xaxis.grid(True, color=GRID, linewidth=1)
ax.set_axisbelow(True)
ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=10, color=GUFO, mec="white", label="Gufo"),
                   Line2D([], [], marker="o", ls="", ms=10, color=OFF, mec="white", label="Strata, optimization off"),
                   Line2D([], [], marker="s", ls="", ms=9, color=EXACT, mec="white", label="Strata EXACT"),
                   Line2D([], [], marker="D", ls="", ms=9, color=FAST, mec="white", label="Strata FAST (output changes)")],
          loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, frameon=False, fontsize=10, columnspacing=1.4)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "fig3_jamcqa.png"))
plt.close(fig)

# Figure 4: one long request plus short queries
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.4), dpi=150, gridspec_kw={"width_ratios": [1, 1.25], "wspace": 0.42})
names = ["Gufo 0.42.0\n(2 sessions)", "Strata GGUF\n(2 slots)", "Strata Compact\n(2 slots)"]
cols = [GUFO, OFF, OFF]
long_s = [213.6, 1359.6, 1417.9]
ys = [2, 1, 0]
a1.barh(ys, long_s, height=0.5, color=cols, edgecolor="white", linewidth=2)
for y, v in zip(ys, long_s):
    a1.text(v + 25, y, f"{v:,.0f} s", va="center", ha="left", fontsize=10.5, color=INK)
a1.set_yticks(ys)
a1.set_yticklabels(names)
a1.set_xlim(0, 1850)
a1.set_xlabel("seconds", fontsize=10.5, color=SUB)
a1.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
a1.set_title("Time to finish the 515K-token request", fontsize=12.5, color=INK, loc="left", pad=10)
rng = [(0.12, 1.73, 0.65), (0.93, 1306.4, 634.9), (30.0, 1413.1, None)]
for y, (lo, hi, med), c in zip(ys, rng, cols):
    a2.plot([lo, hi], [y, y], color=c, linewidth=7, solid_capstyle="round", alpha=0.45)
    if med is not None:
        a2.plot(med, y, "o", ms=11, color=c, mec="white", mew=2)
a2.text(0.1, 2 + 0.32, "0.12–1.73 s (median 0.65 s)", va="center", ha="left", fontsize=10, color=INK)
a2.text(0.1, 1 + 0.32, "0.93–1,306 s (median 635 s)", va="center", ha="left", fontsize=10, color=INK)
a2.text(0.1, 0 + 0.32, "30–1,413 s (all waited until the long prompt was read)", va="center", ha="left", fontsize=10, color=INK)
a2.set_xscale("log")
a2.set_xlim(0.08, 3000)
a2.set_ylim(-0.6, 2.6)
a1.set_ylim(-0.6, 2.6)
a2.set_yticks(ys)
a2.set_yticklabels([])
a2.set_xticks([0.1, 1, 10, 100, 1000])
a2.set_xticklabels(["0.1", "1", "10", "100", "1,000"])
a2.set_xlabel("seconds (log scale)", fontsize=10.5, color=SUB)
a2.set_title("Short queries sent meanwhile: time to first token", fontsize=12.5, color=INK, loc="left", pad=10)
for ax in (a1, a2):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#bdbdbd")
    ax.tick_params(axis="both", which="both", length=0, labelsize=10.5, colors=INK)
    ax.xaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
fig.subplots_adjust(left=0.15, right=0.98, top=0.88, bottom=0.14)
fig.savefig(os.path.join(OUT, "fig4_long_and_short.png"))
plt.close(fig)
print("ok")
