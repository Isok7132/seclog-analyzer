from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="home"),
    path("about/", views.about, name="about"),
    path("events/", views.event_list, name="event_list"),
    path("events/<int:pk>/", views.event_detail, name="event_detail"),
    path("search/", views.search, name="search"),
    path("dangerous/", views.dangerous_events, name="dangerous_events"),
    path("statistics/", views.statistics, name="statistics"),
    path("analytics/", views.analytics_page, name="analytics"),
    path("charts/", views.charts_page, name="charts"),
    path("upload/", views.upload, name="upload"),
]