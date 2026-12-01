from django.db import models
from django.utils import timezone

from .constants import (
    EVENT_TYPE_CHOICES,
    EVENT_TYPE_LABELS,
    SEVERITY_CHOICES,
    SEVERITY_LABELS,
)


class SecurityEvent(models.Model):
    """Ақпараттық қауіпсіздік журналындағы бір оқиға."""

    timestamp = models.DateTimeField("Уақыты", db_index=True)
    source_ip = models.GenericIPAddressField("Бастапқы IP")
    username = models.CharField("Пайдаланушы", max_length=50, blank=True)
    event_type = models.CharField(
        "Оқиға түрі",
        max_length=20,
        choices=EVENT_TYPE_CHOICES
    )
    severity = models.CharField(
        "Қауіптілік деңгейі",
        max_length=10,
        choices=SEVERITY_CHOICES
    )
    message = models.CharField("Сипаттама", max_length=255, blank=True)
    is_reviewed = models.BooleanField("Қаралды", default=False)

    class Meta:
        ordering = ["-timestamp"]
        verbose_name = "Қауіпсіздік оқиғасы"
        verbose_name_plural = "Қауіпсіздік оқиғалары"

    def __str__(self):
        local = timezone.localtime(self.timestamp)
        return f"{local:%d.%m.%Y %H:%M} | {self.source_ip} | {self.event_type}"

    @property
    def severity_label(self):
        return SEVERITY_LABELS.get(self.severity, self.severity)

    @property
    def event_type_label(self):
        return EVENT_TYPE_LABELS.get(self.event_type, self.event_type)