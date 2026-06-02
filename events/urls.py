from django.urls import path

from . import views

app_name = "events"
urlpatterns = [
    path("", views.get_events, name="get_events"),
    path("<int:id>/", views.get_event_item, name="get_event_item"),
    path("<int:id>/active", views.toggle_event_active, name="toggle_event_active"),
]
