from django.urls import path

from apps.progress.views import (
    ActivityHistoryView,
    ProgressOverviewView,
    complete_module,
    start_module,
)

app_name = 'progress'

urlpatterns = [
    path('', ProgressOverviewView.as_view(), name='overview'),
    path('start/<slug:slug>/', start_module, name='start_module'),
    path('complete/<slug:slug>/', complete_module, name='complete_module'),
    path('history/', ActivityHistoryView.as_view(), name='history'),
]
