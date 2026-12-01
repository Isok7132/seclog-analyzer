
"""Pandas арқылы журнал деректерін талдау (Django-ға тәуелсіз)."""

import pandas as pd

from .constants import EVENT_TYPE_LABELS, SEVERITY_LABELS


def summary(df):
    """Басты көрсеткіштер (KPI)."""
    if df.empty:
        return {
            "total": 0,
            "critical": 0,
            "failed_logins": 0,
            "unique_ips": 0,
            "reviewed": 0,
        }

    return {
        "total": int(len(df)),
        "critical": int((df["severity"] == "critical").sum()),
        "failed_logins": int((df["event_type"] == "LOGIN_FAILED").sum()),
        "unique_ips": int(df["source_ip"].nunique()),
        "reviewed": int(df["is_reviewed"].astype(bool).sum()),
    }


def _count_by(df, column, labels):
    """Бағанды топтап санау; барлық кілт (нөлдік те) кестеде болады."""
    counts = df.groupby(column).size().reindex(list(labels), fill_value=0)
    out = counts.rename("count").rename_axis(column).reset_index()
    out["label"] = out[column].map(labels)

    total = int(out["count"].sum())
    out["share"] = (
        (out["count"] / total * 100).round(1) if total else 0.0
    )

    return out[[column, "label", "count", "share"]]


def by_event_type(df):
    """Оқиға түрі бойынша саны (көптен азға қарай)."""
    out = _count_by(df, "event_type", EVENT_TYPE_LABELS)
    return out.sort_values(
        "count", ascending=False
    ).reset_index(drop=True)


def by_severity(df):
    """Қауіптілік деңгейі бойынша саны."""
    return _count_by(df, "severity", SEVERITY_LABELS)


def per_day(df):
    """Күн сайынғы оқиғалар саны (оқиға болмаған күндер де 0 болып кіреді)."""
    if df.empty:
        return pd.DataFrame({"date": [], "count": []})

    counts = df["timestamp"].dt.date.value_counts().sort_index()
    full = pd.date_range(
        counts.index.min(), counts.index.max(), freq="D"
    ).date
    counts = counts.reindex(full, fill_value=0)

    return pd.DataFrame({
        "date": full,
        "count": counts.to_numpy(),
    })


def top_ips(df, n=10):
    """Ең белсенді IP мекенжайлары."""
    columns = ["source_ip", "events", "critical", "failed_logins"]

    if df.empty:
        return pd.DataFrame(columns=columns)

    work = df.assign(
        is_critical=df["severity"].eq("critical"),
        is_failed=df["event_type"].eq("LOGIN_FAILED"),
    )

    out = (
        work.groupby("source_ip")
        .agg(
            events=("id", "size"),
            critical=("is_critical", "sum"),
            failed_logins=("is_failed", "sum"),
        )
        .reset_index()
        .sort_values(
            ["events", "critical"], ascending=False
        )
        .head(n)
        .reset_index(drop=True)
    )

    return out[columns]


def suspicious_ips(df, threshold=5):
    """Brute-force күдікті IP: сәтсіз кіру әрекеті threshold-тан кем емес."""
    columns = [
        "source_ip", "attempts", "users",
        "first_seen", "last_seen", "then_success"
    ]

    failed = df[df["event_type"] == "LOGIN_FAILED"]

    if failed.empty:
        return pd.DataFrame(columns=columns)

    out = (
        failed.groupby("source_ip")
        .agg(
            attempts=("id", "size"),
            users=("username", "nunique"),
            first_seen=("timestamp", "min"),
            last_seen=("timestamp", "max"),
        )
        .reset_index()
    )

    out = out[out["attempts"] >= threshold].sort_values(
        "attempts", ascending=False
    ).copy()

    # Шабуылдан кейін сол IP-ден сәтті кіру болды ма?
    success_ips = set(
        df.loc[
            df["event_type"] == "LOGIN_SUCCESS", "source_ip"
        ]
    )

    out["then_success"] = out["source_ip"].map(
        lambda ip: "Иә" if ip in success_ips else "Жоқ"
    )

    for col in ("first_seen", "last_seen"):
        out[col] = out[col].dt.strftime("%d.%m.%Y %H:%M")

    return out[columns].reset_index(drop=True)


def to_table(df, headers=None):
    """DataFrame-ді HTML кестесіне айналдыру."""
    if headers:
        df = df[list(headers)].rename(columns=headers)

    return df.to_html(
        classes="table",
        index=False,
        border=0,
        na_rep="—",
        escape=True,
    )
