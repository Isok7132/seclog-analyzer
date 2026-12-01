import time
import io
import pandas as pd

from django.db.models import Count, Q, Sum
from django.http import Http404, HttpResponse
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape
from django.shortcuts import render
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from sales.models import Sale

from .models import SecurityEvent
from .constants import EVENT_TYPE_LABELS
from . import analytics, charts, cleaning, services
from .forms import UploadForm


def event_rows(events):
    rows = []

    for event in events:
        url = reverse("event_detail", args=[event.pk])
        date = timezone.localtime(event.timestamp).strftime("%d.%m.%Y %H:%M")

        rows.append(
            f'<li><a href="{url}">{date}</a> '
            f'{escape(event.source_ip)} - '
            f'{escape(event.username)} - '
            f'{escape(event.event_type_label)} '
            f'({escape(event.severity_label)})</li>'
        )

    return "".join(rows)


def search_form(q="", event_type="", severity=""):
    severity_options = '<option value="">Барлық деңгейлер</option>'

    for value, label in SecurityEvent._meta.get_field("severity").choices:
        selected = "selected" if severity == value else ""
        severity_options += (
            f'<option value="{escape(value)}" {selected}>'
            f'{escape(label)}</option>'
        )

    return f"""
    <h2>Оқиғаларды іздеу</h2>

    <form method="get" action="{reverse('search')}">
        <p>
            <input type="text" name="q"
            placeholder="IP, пайдаланушы немесе хабарлама"
            value="{escape(q)}">
        </p>

        <p>
            <input type="text" name="event_type"
            placeholder="Оқиға түрі"
            value="{escape(event_type)}">
        </p>

        <p>
            <select name="severity">
                {severity_options}
            </select>
        </p>

        <button type="submit">Іздеу</button>
        <a href="{reverse('event_list')}">Тазалау</a>
    </form>
    <hr>
    """


def index(request):
    """Басты бет — жиынтық панель."""

    events = SecurityEvent.objects.all()
    df = services.get_events_dataframe()
    files = charts.build_all(df, settings.CHARTS_DIR)

    # Сатылым бойынша жалпы түсім
    revenue = Sale.objects.aggregate(
        total=Sum("amount")
    )["total"] or 0

    # Ең үздік санат
    top = (
        Sale.objects.values("category")
        .annotate(total=Sum("amount"))
        .order_by("-total")
        .first()
    )

    top_category = top["category"] if top else "—"

    context = {
        "total": events.count(),
        "revenue": revenue,
        "top_category": top_category,
        "critical": events.filter(severity="critical").count(),
        "failed_logins": events.filter(
            event_type="LOGIN_FAILED"
        ).count(),
        "unique_ips": events.values("source_ip").distinct().count(),
        "latest": events[:5],
        "charts": chart_paths(files),
        "stamp": int(time.time()),
        "suspicious_table": analytics.to_table(
            analytics.suspicious_ips(df, threshold=5).head(5),
            headers={
                "source_ip": "IP мекенжайы",
                "attempts": "Сәтсіз әрекет",
                "then_success": "Кейін сәтті кірді ме?",
            },
        ),
    }

    return render(request, "logs/home.html", context)

def about(request):
    return HttpResponse("""
    <html>
    <head><meta charset="UTF-8"><title>Жоба туралы</title></head>
    <body>
        <h1>Жоба туралы</h1>
        <p>SecLog Analyzer ақпараттық қауіпсіздік оқиғаларын
        жинауға және талдауға арналған жүйе.</p>
        <a href="/">Басты бет</a>
    </body>
    </html>
    """)


def event_list(request):
    events = SecurityEvent.objects.all().order_by("-timestamp")
    total = events.count()

    return render(request, "logs/event_list.html", {
        "events": events,
        "total": total,
    })

def event_detail(request, pk):
    try:
        event = SecurityEvent.objects.get(pk=pk)
    except SecurityEvent.DoesNotExist:
        raise Http404("Оқиға табылмады")

    return render(request, "logs/event_detail.html", {
        "event": event,
    })

def search(request):
    q = request.GET.get("q", "").strip()
    event_type = request.GET.get("event_type", "").strip()
    severity = request.GET.get("severity", "").strip()

    events = SecurityEvent.objects.all().order_by("-timestamp")

    # IP, пайдаланушы, хабарлама және оқиға коды бойынша іздеу
    if q:
        condition = (
            Q(source_ip__icontains=q) |
            Q(username__icontains=q) |
            Q(message__icontains=q) |
            Q(event_type__icontains=q)
        )

        # Қазақша оқиға атауын ағылшынша кодпен сәйкестендіру
        for code, label in EVENT_TYPE_LABELS.items():
            if q.casefold() in str(label).casefold():
                condition |= Q(event_type=code)

        events = events.filter(condition)

    # Оқиға түрі бойынша іздеу
    if event_type:
        condition = Q(event_type__icontains=event_type)

        for code, label in EVENT_TYPE_LABELS.items():
            if (
                event_type.casefold() in str(label).casefold()
                or str(label).casefold() in event_type.casefold()
            ):
                condition |= Q(event_type=code)

        events = events.filter(condition)

    # Қауіптілік деңгейі бойынша сүзгілеу
    if severity:
        events = events.filter(severity=severity)

    total = SecurityEvent.objects.count()
    found = events.count()

    return HttpResponse(f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Іздеу нәтижелері</title>
    </head>
    <body>
        <h1>Іздеу нәтижелері</h1>

        <p>Барлық оқиғалар саны: {total}</p>
        <p>Табылған оқиғалар саны: {found}</p>

        {search_form(q, event_type, severity)}

        <h2>Оқиғалар тізімі</h2>

        <ul>{event_rows(events)}</ul>

        <p><a href="{reverse('event_list')}">Басты бет</a></p>
    </body>
    </html>
    """)

def dangerous_events(request):
    events = SecurityEvent.objects.filter(
        severity__in=["high", "critical"]
    ).order_by("-timestamp")

    total = events.count()

    return HttpResponse(f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Қауіпті оқиғалар</title>
    </head>
    <body>
        <h1>Қауіпті оқиғалар</h1>

        <p>Жоғары және критикалық деңгейдегі оқиғалар саны: {total}</p>

        <h2>Оқиғалар тізімі</h2>
        <ul>{event_rows(events)}</ul>

        <p><a href="/">Басты бет</a></p>
    </body>
    </html>
    """)

def statistics(request):
    total = SecurityEvent.objects.count()

    by_severity = (
        SecurityEvent.objects
        .values("severity")
        .annotate(count=Count("id"))
        .order_by("severity")
    )

    by_type = (
        SecurityEvent.objects
        .values("event_type")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    severity_html = "".join(
        f"<li>{escape(item['severity'])}: {item['count']}</li>"
        for item in by_severity
    )

    type_html = "".join(
        f"<li>{escape(EVENT_TYPE_LABELS.get(item['event_type'], item['event_type']))}: {item['count']}</li>"
        for item in by_type
    )

    return HttpResponse(f"""
    <html>
    <head><meta charset="UTF-8"><title>Статистика</title></head>
    <body>
        <h1>Оқиғалар статистикасы</h1>
        <p>Барлық оқиғалар саны: {total}</p>

        <h2>Қауіптілік деңгейлері бойынша</h2>
        <ul>{severity_html}</ul>

        <h2>Оқиға түрлері бойынша</h2>
        <ul>{type_html}</ul>

        <a href="/">Басты бет</a>
    </body>
    </html>
    """)


def analytics_page(request):
    """Pandas талдауы: кестелер HTML түрінде шығады."""
    try:
        threshold = max(
            1,
            min(int(request.GET.get("threshold", 5)), 1000)
        )
    except ValueError:
        threshold = 5

    df = services.get_events_dataframe()

    context = {
        "stats": analytics.summary(df),
        "threshold": threshold,

        "type_table": analytics.to_table(
            analytics.by_event_type(df),
            {
                "label": "Оқиға түрі",
                "count": "Саны",
                "share": "Үлесі, %",
            },
        ),

        "severity_table": analytics.to_table(
            analytics.by_severity(df),
            {
                "label": "Қауіптілік деңгейі",
                "count": "Саны",
                "share": "Үлесі, %",
            },
        ),

        "ips_table": analytics.to_table(
            analytics.top_ips(df),
            {
                "source_ip": "IP мекенжайы",
                "events": "Оқиғалар",
                "critical": "Критикалық",
                "failed_logins": "Сәтсіз кіру",
            },
        ),

        "suspicious_table": analytics.to_table(
            analytics.suspicious_ips(df, threshold=threshold),
            {
                "source_ip": "IP мекенжайы",
                "attempts": "Сәтсіз әрекет",
                "users": "Пайдаланушы саны",
                "first_seen": "Алғашқы",
                "last_seen": "Соңғы",
                "then_success": "Кейін сәтті кірді ме?",
            },
        ),
    }

    return render(request, "logs/analytics.html", context)

def chart_paths(files):
    """PNG файлдарын static жолдарына айналдырады."""
    return {
        key: f"logs/charts/{name}"
        for key, name in files.items()
    }


def charts_page(request):
    """Графиктерді PNG етіп сақтап, бетте көрсету."""
    df = services.get_events_dataframe()
    files = charts.build_all(df, settings.CHARTS_DIR)

    context = {
        "charts": chart_paths(files),
        "stamp": int(time.time()),
    }

    return render(request, "logs/charts.html", context)

@login_required
def upload(request):
    """CSV жүктеу -> Pandas арқылы тазарту -> базаға сақтау."""
    report = None

    if request.method == "POST":
        form = UploadForm(request.POST, request.FILES)

        if form.is_valid():
            uploaded = form.cleaned_data["csv_file"]

            try:
                raw = pd.read_csv(
                    io.BytesIO(uploaded.read()),
                    dtype=str,
                    keep_default_na=False,
                    encoding="utf-8-sig",
                )

                clean, report = cleaning.clean_events_df(
                    raw,
                    settings.TIME_ZONE
                )

            except ValueError as exc:
                form.add_error(
                    "csv_file",
                    f"Файлды оқу мүмкін болмады: {exc}"
                )
            else:
                report["saved"] = services.import_events_df(clean)
                messages.success(
                    request,
                    f"{report['saved']} оқиға базаға сақталды."
                )
    else:
        form = UploadForm()

    return render(
        request,
        "logs/upload.html",
        {"form": form, "report": report}
    )