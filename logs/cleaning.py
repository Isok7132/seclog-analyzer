
"""CSV журналын Pandas арқылы тазарту және тексеру (Django-ға тәуелсіз)."""

import ipaddress
import pandas as pd

from .constants import EVENT_TYPES, SEVERITIES


REQUIRED_COLUMNS = [
    "timestamp",
    "source_ip",
    "username",
    "event_type",
    "severity",
]

ALL_COLUMNS = REQUIRED_COLUMNS + ["message"]
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def _is_ip(value):
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def clean_events_df(raw, tz="Asia/Almaty"):
    """
    Шикі DataFrame-ді тексеріп, жарамды жолдарды қайтарады.

    Қайтарады: (таза DataFrame, есеп dict).
    Жарамсыз жолдар тастап кетіледі,
    ал тастау себептері есепте саналады.
    """

    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError(
            "CSV файлында міндетті бағандар жоқ: " + ", ".join(missing)
        )

    df = raw.copy()

    if "message" not in df.columns:
        df["message"] = ""

    df = df[ALL_COLUMNS]

    # 1. Барлық мәнді мәтінге айналдыру, бос мәндер мен артық бос орындарды тазалау
    for col in ALL_COLUMNS:
        df[col] = df[col].fillna("").astype(str).str.strip()

    # 2. Жазылуын біріздендіру
    df["event_type"] = df["event_type"].str.upper()
    df["severity"] = df["severity"].str.lower()

    report = {"total": len(df)}

    # 3. Уақытты тексеру
    ts = pd.to_datetime(
        df["timestamp"],
        format=TIME_FORMAT,
        errors="coerce"
    )
    ts = ts.dt.tz_localize(
        tz,
        ambiguous="NaT",
        nonexistent="NaT"
    )

    bad = ts.isna()
    report["invalid_timestamp"] = int(bad.sum())
    df = df.assign(timestamp=ts)[~bad].copy()

    # 4. IP мекенжайын тексеру
    ok = df["source_ip"].map(_is_ip).astype(bool)
    report["invalid_ip"] = int((~ok).sum())
    df = df[ok].copy()

    df["source_ip"] = df["source_ip"].map(
        lambda v: str(ipaddress.ip_address(v))
    )

    # 5. Оқиға түрі мен қауіптілік деңгейін тексеру
    ok = df["event_type"].isin(EVENT_TYPES)
    report["invalid_event_type"] = int((~ok).sum())
    df = df[ok].copy()

    ok = df["severity"].isin(SEVERITIES)
    report["invalid_severity"] = int((~ok).sum())
    df = df[ok].copy()

    # 6. Ұзындықты шектеу
    df["username"] = df["username"].str.slice(0, 50)
    df["message"] = df["message"].str.slice(0, 255)

    # 7. Қайталанатын жолдарды алып тастау
    before = len(df)
    df = df.drop_duplicates(
        subset=["timestamp", "source_ip", "username", "event_type"]
    )
    report["duplicates"] = before - len(df)

    df = df.reset_index(drop=True)
    report["valid"] = len(df)
    report["skipped"] = report["total"] - report["valid"]

    return df, report
