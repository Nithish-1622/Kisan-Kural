from django.urls import re_path

from . import views

urlpatterns = [
    re_path(r"^health/?$", views.health, name="health"),
    re_path(r"^query/?$", views.query_view, name="query"),
    re_path(r"^speech/stt/?$", views.stt_view, name="speech-stt"),
    re_path(r"^speech/tts/?$", views.tts_view, name="speech-tts"),
    re_path(r"^mandi-prices/?$", views.mandi_prices_view, name="mandi-prices"),
    re_path(r"^weather/?$", views.weather_view, name="weather"),
    re_path(r"^reminders/?$", views.reminders_view, name="reminders"),
    re_path(r"^reminders/(?P<pk>\d+)/?$", views.reminder_detail_view, name="reminder-detail"),
    re_path(r"^corrections/?$", views.corrections_view, name="corrections"),
    re_path(r"^callback/?$", views.callback_view, name="callback"),
    re_path(r"^organic-guide/?$", views.organic_guide_view, name="organic-guide"),
]
