
from django.shortcuts import render, get_object_or_404

from .sample_data import SALES


def home(request):
    total = len(SALES)
    revenue = sum(sale["amount"] for sale in SALES)

    categories = {}
    for sale in SALES:
        category = sale["category"]
        categories[category] = categories.get(category, 0) + sale["amount"]

    top_category = max(categories, key=categories.get) if categories else "-"

    context = {
        "total": total,
        "revenue": revenue,
        "top_category": top_category,
        "sales": SALES,
    }

    return render(request, "sales/home.html", context)


def sale_list(request):
    context = {
        "sales": SALES,
    }
    return render(request, "sales/sale_list.html", context)


def sale_detail(request, sku):
    sale = next(
        (item for item in SALES if item["sku"] == sku),
        None
    )

    if sale is None:
        from django.http import Http404
        raise Http404("Сатылым табылмады")

    return render(request, "sales/sale_detail.html", {"sale": sale})
