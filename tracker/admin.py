"""
Tracker App - Admin Registration
"""

from django.contrib import admin
from .models import ProductivityLog, PomodoroSession, UserGoal, Habit, HabitLog, StreakTracker


@admin.register(ProductivityLog)
class ProductivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'hours_worked', 'tasks_completed', 'productivity_score']
    list_filter = ['date', 'user']
    search_fields = ['user__username']
    ordering = ['-date']

    def productivity_score(self, obj):
        return obj.productivity_score
    productivity_score.short_description = 'Score'


@admin.register(PomodoroSession)
class PomodoroSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'duration_minutes', 'completed']
    list_filter = ['completed', 'date']


@admin.register(UserGoal)
class UserGoalAdmin(admin.ModelAdmin):
    list_display = ['user', 'daily_hours_goal', 'daily_tasks_goal', 'weekly_hours_goal']


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ['user', 'name', 'icon', 'is_active']
    list_filter = ['is_active']


@admin.register(HabitLog)
class HabitLogAdmin(admin.ModelAdmin):
    list_display = ['habit', 'date', 'completed']
    list_filter = ['completed', 'date']


@admin.register(StreakTracker)
class StreakTrackerAdmin(admin.ModelAdmin):
    list_display = ['user', 'current_streak', 'longest_streak', 'last_active_date']
