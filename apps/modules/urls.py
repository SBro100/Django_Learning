from django.urls import path
from . import views

app_name = 'modules'

urlpatterns = [
    path('<slug:slug>/', views.ModuleDetailView.as_view(), name='detail'),
    path('<slug:slug>/complete/', views.mark_module_complete, name='complete'),
]
