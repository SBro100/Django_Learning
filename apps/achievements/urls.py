from django.urls import path

from apps.achievements import views

app_name = 'achievements'

urlpatterns = [
    path('', views.AchievementsView.as_view(), name='achievements'),
    path('check/', views.check_badges, name='check_badges'),
    path('leaderboard/', views.LeaderboardView.as_view(), name='leaderboard'),
]
