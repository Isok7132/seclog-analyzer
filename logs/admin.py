
from django.contrib import admin
from django.utils.html import format_html

from .models import SecurityEvent

SEVERITY_COLORS = {
    "low": "#2c7a3f",
    "medium": "#a66b00",
    "high": "#c24a0c",
    "critical": "#b3261e",
}


@admin.register(SecurityEvent)
class SecurityEventAdmin(admin.ModelAdmin):
    list_display = (
        "timestamp",
        "source_ip",
        "username",
        "event_type",
        "severity_badge",
        "is_reviewed",
    )

    list_filter = ("severity", "event_type", "is_reviewed")
    search_fields = ("source_ip", "username", "message")
    date_hierarchy = "timestamp"
    list_editable = ("is_reviewed",)
    list_per_page = 25
    actions = ["mark_reviewed", "mark_unreviewed"]

    @admin.display(description="Қауіптілік деңгейі")
    def severity_badge(self, obj):
        return format_html(
            '<b style="color:{}">{}</b>',
            SEVERITY_COLORS.get(obj.severity, "#333"),
            obj.severity_label,
        )

    @admin.action(description="Таңдалған оқиғаларды «қаралды» деп белгілеу")
    def mark_reviewed(self, request, queryset):
        updated = queryset.update(is_reviewed=True)
        self.message_user(
            request,
            f"{updated} оқиға «қаралды» деп белгіленді."
        )

    @admin.action(description="Таңдалған оқиғалардан «қаралды» белгісін алу")
    def mark_unreviewed(self, request, queryset):
        updated = queryset.update(is_reviewed=False)
        self.message_user(
            request,
            f"{updated} оқиғадан белгі алынды."
        )
