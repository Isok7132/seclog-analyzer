
"""Django ORM мен Pandas арасындағы көпір."""

import pandas as pd
from django.conf import settings

from .models import SecurityEvent


FIELDS = [
    "id",
    "timestamp",
    "source_ip",
    "username",
    "event_type",
    "severity",
    "message",
    "is_reviewed",
]


def get_events_dataframe(queryset=None):
    """QuerySet-ті DataFrame-ге айналдырады."""

    qs = (
        SecurityEvent.objects.all()
        if queryset is None
        else queryset
    )

    df = pd.DataFrame(
        list(qs.values(*FIELDS)),
        columns=FIELDS,
    )

    if not df.empty:
        df["timestamp"] = (
            pd.to_datetime(df["timestamp"], utc=True)
            .dt.tz_convert(settings.TIME_ZONE)
        )

    return df


def import_events_df(df):
    """Тазартылған DataFrame мәліметтерін базаға жазады."""
    events = [
        SecurityEvent(
            timestamp=row.timestamp.to_pydatetime(),
            source_ip=row.source_ip,
            username=row.username,
            event_type=row.event_type,
            severity=row.severity,
            message=row.message,
        )
        for row in df.itertuples(index=False)
    ]

    SecurityEvent.objects.bulk_create(events, batch_size=500)
    return len(events)
