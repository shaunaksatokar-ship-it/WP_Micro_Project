"""
Tracker App - URL Configuration
"""

from django.urls import path
from . import views

urlpatterns = [
    path('log/', views.log_productivity, name='log_productivity'),
    path('log/edit/<int:pk>/', views.edit_log, name='edit_log'),
    path('log/delete/<int:pk>/', views.delete_log, name='delete_log'),
    path('heatmap/', views.heatmap_view, name='heatmap'),
    path('api/heatmap-data/', views.heatmap_data_api, name='heatmap_data_api'),
    path('api/log-pomodoro/', views.log_pomodoro, name='log_pomodoro'),
    path('api/toggle-habit/', views.toggle_habit, name='toggle_habit'),
    path('api/add-habit/', views.add_habit, name='add_habit'),
    path('api/delete-habit/<int:pk>/', views.delete_habit, name='delete_habit'),
    path('api/update-goals/', views.update_goals, name='update_goals'),
    path('api/weekly-chart/', views.weekly_chart_data, name='weekly_chart_data'),
    path('api/monthly-chart/', views.monthly_chart_data, name='monthly_chart_data'),
    path('api/ai-insights/', views.ai_insights, name='ai_insights'),
]
