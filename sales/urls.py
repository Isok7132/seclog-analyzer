
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("sales/", views.sale_list, name="sale_list"),
    path("sales/<str:sku>/", views.sale_detail, name="sale_detail"),
]