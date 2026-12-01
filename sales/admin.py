
from django.contrib import admin
from .models import Sale


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = (
        'sku',
        'category',
        'channel',
        'sold_at',
        'qty',
        'amount',
    )

    list_filter = ('category', 'channel', 'sold_at')
    search_fields = ('sku', 'category')
    ordering = ('-sold_at',)
