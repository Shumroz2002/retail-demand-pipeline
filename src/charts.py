"""Turn the report tables into PNG charts."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files, so it also works on servers with no screen
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

BLUE = "#2a78d6"
INK = "#0b0b0b"
MUTED = "#52514e"
SURFACE = "#fcfcfb"


def _save(fig, path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)
    return path


def bar_chart(df: pd.DataFrame, label: str, value: str, title: str, path, fmt="{:,.0f}") -> Path:
    """Horizontal bars, first row on top, with the value written at each bar's end."""
    fig, ax = plt.subplots(figsize=(8, 0.4 * len(df) + 1), facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    # Bars sit at row positions, so two products with the same name stay separate
    bars = ax.barh(range(len(df)), df[value], color=BLUE, height=0.6)
    ax.set_yticks(range(len(df)), df[label])
    ax.bar_label(bars, labels=[fmt.format(v) for v in df[value]], padding=4, color=MUTED)
    ax.invert_yaxis()
    ax.set_title(title, loc="left", color=INK, fontweight="bold")
    ax.xaxis.set_visible(False)
    ax.tick_params(axis="y", length=0, colors=INK)
    ax.spines[:].set_visible(False)
    return _save(fig, path)


def hour_heatmap(df: pd.DataFrame, path) -> Path:
    """Orders by day of week and hour. Darker means busier."""
    grid = df.pivot(index="order_dow", columns="order_hour_of_day", values="orders")
    grid = grid.reindex(index=range(7), columns=range(24)).fillna(0)
    fig, ax = plt.subplots(figsize=(10, 3.4), facecolor=SURFACE)
    image = ax.imshow(grid, cmap="Blues", aspect="auto", vmin=0)
    ax.set_xticks(range(0, 24, 3))
    ax.set_yticks(range(7))
    ax.set_xlabel("Hour of day", color=MUTED)
    ax.set_ylabel("Day code (0-6)", color=MUTED)
    ax.set_title("Orders by day and hour", loc="left", color=INK, fontweight="bold")
    ax.tick_params(length=0, colors=INK)
    ax.spines[:].set_visible(False)
    bar = fig.colorbar(image, ax=ax, pad=0.02)
    bar.set_label("Orders", color=MUTED)
    bar.outline.set_visible(False)
    return _save(fig, path)
