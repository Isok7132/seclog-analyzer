
"""Matplotlib графиктерін PNG файл ретінде сақтау (Django-ға тәуелсіз)."""

import threading
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from . import analytics

BAR_COLOR = "#2F5D8A"

SEVERITY_COLORS = {
    "low": "#4C9BE8",
    "medium": "#F2B134",
    "high": "#E8743B",
    "critical": "#B3261E",
}

# Бірнеше сұраныс қатар келгенде графиктер араласпауы үшін
_lock = threading.Lock()


def _finish(fig, out_dir, name):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out / name, dpi=110)
    plt.close(fig)
    return name


def _no_data(ax):
    ax.text(
        0.5, 0.5, "Деректер жоқ",
        ha="center",
        va="center",
        transform=ax.transAxes,
        fontsize=14,
        color="#666",
    )
    ax.set_axis_off()


def events_by_type(df, out_dir):
    """Оқиға түрлері бойынша көлденең бағаналы график."""
    data = analytics.by_event_type(df).sort_values("count")
    fig, ax = plt.subplots(figsize=(8, 4.2))

    if data["count"].sum() == 0:
        _no_data(ax)
    else:
        bars = ax.barh(
            data["label"],
            data["count"],
            color=BAR_COLOR,
        )
        ax.bar_label(bars, padding=3)
        ax.set_xlabel("Оқиғалар саны")
        ax.set_title("Оқиғалар түрі бойынша")
        ax.spines[["top", "right"]].set_visible(False)

    return _finish(fig, out_dir, "events_by_type.png")


def severity_share(df, out_dir):
    """Қауіптілік деңгейлерінің үлесі (дөңгелек диаграмма)."""
    data = analytics.by_severity(df)
    data = data[data["count"] > 0]

    fig, ax = plt.subplots(figsize=(5.6, 4.2))

    if data.empty:
        _no_data(ax)
    else:
        labels = [
            f"{label}\n{count} ({share:.0f}%)"
            for label, count, share in zip(
                data["label"], data["count"], data["share"]
            )
        ]

        ax.pie(
            data["count"],
            labels=labels,
            colors=[SEVERITY_COLORS[s] for s in data["severity"]],
            startangle=90,
            counterclock=False,
            wedgeprops={
                "edgecolor": "white",
                "linewidth": 1.5,
            },
        )
        ax.set_title("Қауіптілік деңгейі бойынша үлес")

    return _finish(fig, out_dir, "severity_share.png")


def events_per_day(df, out_dir):
    """Күн сайынғы оқиғалар динамикасы (сызықтық график)."""
    data = analytics.per_day(df)
    fig, ax = plt.subplots(figsize=(8, 4.2))

    if data.empty:
        _no_data(ax)
    else:
        ax.plot(
            data["date"],
            data["count"],
            marker="o",
            color=BAR_COLOR,
        )
        ax.set_title("Күн сайынғы оқиғалар саны")
        ax.set_ylabel("Оқиғалар саны")
        ax.set_ylim(bottom=0)
        ax.grid(axis="y", alpha=0.3)
        ax.xaxis.set_major_formatter(
            mdates.DateFormatter("%d.%m")
        )
        ax.spines[["top", "right"]].set_visible(False)
        fig.autofmt_xdate()

    return _finish(fig, out_dir, "events_per_day.png")


def top_ips(df, out_dir, n=8):
    """Ең белсенді IP мекенжайлары."""
    data = analytics.top_ips(df, n=n).sort_values("events")
    fig, ax = plt.subplots(figsize=(8, 4.2))

    if data.empty:
        _no_data(ax)
    else:
        bars = ax.barh(
            data["source_ip"],
            data["events"],
            color="#7A5C99",
        )
        ax.bar_label(bars, padding=3)
        ax.set_xlabel("Оқиғалар саны")
        ax.set_title("Ең белсенді IP мекенжайлары")
        ax.spines[["top", "right"]].set_visible(False)

    return _finish(fig, out_dir, "top_ips.png")


def build_all(df, out_dir):
    """Барлық графикті салып, файл атауы сөздігін қайтарады."""
    with _lock:
        return {
            "by_type": events_by_type(df, out_dir),
            "by_severity": severity_share(df, out_dir),
            "per_day": events_per_day(df, out_dir),
            "top_ips": top_ips(df, out_dir),
        }
