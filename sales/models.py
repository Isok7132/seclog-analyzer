
from django.db import models


class Sale(models.Model):
    sku = models.CharField(max_length=50, verbose_name="Тауар коды")
    category = models.CharField(max_length=100, verbose_name="Санат")
    channel = models.CharField(max_length=50, verbose_name="Сату арнасы")
    sold_at = models.DateTimeField(verbose_name="Сатылған күні")
    qty = models.PositiveIntegerField(verbose_name="Саны")
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Түсім"
    )

    def __str__(self):
        return f"{self.sku} - {self.amount}"

    class Meta:
        verbose_name = "Сатылым"
        verbose_name_plural = "Сатылымдар"
