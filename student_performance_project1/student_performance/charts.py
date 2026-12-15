"""Matplotlib charts (return Figure objects; optionally saved as PNG)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analytics import grade_distribution, subject_stats

NAVY, TEAL, AMBER, RED = "#1F3A5F", "#1A8F8F", "#E8A33D", "#D1495B"


def _finish(fig, path):
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig


def grade_distribution_chart(df, path=None):
    if df.empty:
        raise ValueError("No student data to chart.")
    dist = grade_distribution(df)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    colors = [TEAL if g not in ("F", "E") else RED for g in dist.index]
    bars = ax.bar(dist.index, dist.values, color=colors)
    ax.bar_label(bars, padding=2)
    ax.set_title("Grade distribution", color=NAVY, fontweight="bold")
    ax.set_xlabel("Grade")
    ax.set_ylabel("Number of students")
    ax.spines[["top", "right"]].set_visible(False)
    return _finish(fig, path)


def subject_average_chart(df, path=None):
    if df.empty:
        raise ValueError("No student data to chart.")
    st = subject_stats(df)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    bars = ax.barh(st["subject"], st["average"], color=NAVY)
    ax.bar_label(bars, fmt="%.1f", padding=3)
    ax.axvline(40, color=RED, linestyle="--", linewidth=1)
    ax.text(40.8, len(st) - 0.55, "pass mark (40)", color=RED, fontsize=8)
    ax.set_xlim(0, 100)
    ax.set_title("Subject-wise average marks", color=NAVY, fontweight="bold")
    ax.invert_yaxis()
    ax.spines[["top", "right"]].set_visible(False)
    return _finish(fig, path)
