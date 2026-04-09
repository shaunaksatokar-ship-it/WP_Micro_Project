"""
Tracker App - Models
Core data models for productivity tracking
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date, timedelta


class ProductivityLog(models.Model):
    """
    Main productivity log entry - tracks daily work sessions
    Score formula: (hours_worked * 2) + (tasks_completed * 3)
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='productivity_logs')
    date = models.DateField(default=date.today)
    hours_worked = models.FloatField(default=0.0)
    tasks_completed = models.IntegerField(default=0)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.user.username} - {self.date} | {self.hours_worked}h | {self.tasks_completed} tasks"

    @property
    def productivity_score(self):
        """Calculate productivity score using the defined formula"""
        return (self.hours_worked * 2) + (self.tasks_completed * 3)

    @property
    def score_level(self):
        """Return color level based on score (for heatmap intensity)"""
        score = self.productivity_score
        if score == 0:
            return 0
        elif score < 10:
            return 1
        elif score < 20:
            return 2
        elif score < 35:
            return 3
        else:
            return 4


class PomodoroSession(models.Model):
    """Track completed Pomodoro timer sessions"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pomodoro_sessions')
    date = models.DateField(default=date.today)
    duration_minutes = models.IntegerField(default=25)
    completed = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - Pomodoro {self.duration_minutes}min on {self.date}"


class UserGoal(models.Model):
    """User's daily productivity goals"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='goal')
    daily_hours_goal = models.FloatField(default=6.0)
    daily_tasks_goal = models.IntegerField(default=5)
    weekly_hours_goal = models.FloatField(default=30.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - Goals: {self.daily_hours_goal}h/day, {self.daily_tasks_goal} tasks/day"

    def get_today_completion(self):
        """Get today's goal completion percentage"""
        today_log = ProductivityLog.objects.filter(
            user=self.user, date=date.today()
        ).first()

        if not today_log:
            return {'hours_pct': 0, 'tasks_pct': 0, 'overall_pct': 0}

        hours_pct = min(100, (today_log.hours_worked / self.daily_hours_goal) * 100)
        tasks_pct = min(100, (today_log.tasks_completed / self.daily_tasks_goal) * 100)
        overall_pct = (hours_pct + tasks_pct) / 2

        return {
            'hours_pct': round(hours_pct, 1),
            'tasks_pct': round(tasks_pct, 1),
            'overall_pct': round(overall_pct, 1),
        }


class Habit(models.Model):
    """User-defined habits to track daily"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='habits')
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=10, default='✅')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.name}"

    def is_completed_today(self):
        return HabitLog.objects.filter(
            habit=self, date=date.today(), completed=True
        ).exists()


class HabitLog(models.Model):
    """Daily habit completion log"""
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name='logs')
    date = models.DateField(default=date.today)
    completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ['habit', 'date']

    def __str__(self):
        status = "✅" if self.completed else "❌"
        return f"{self.habit.name} - {self.date} {status}"


class StreakTracker(models.Model):
    """Track user's consecutive activity streaks"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='streak')
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    last_active_date = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - Streak: {self.current_streak} days"

    def update_streak(self):
        """Recalculate streak based on productivity logs"""
        today = date.today()
        yesterday = today - timedelta(days=1)

        # Get all dates with activity
        active_dates = set(
            ProductivityLog.objects.filter(
                user=self.user,
                hours_worked__gt=0
            ).values_list('date', flat=True)
        )

        if today in active_dates:
            if self.last_active_date == yesterday:
                # Continuing an existing streak
                self.current_streak += 1
            elif self.last_active_date != today:
                # Gap in streak — restart
                self.current_streak = 1
            # else: already counted today, no change
            self.last_active_date = today
        elif self.last_active_date and self.last_active_date < yesterday:
            # Missed yesterday — streak broken
            self.current_streak = 0

        self.longest_streak = max(self.longest_streak, self.current_streak)
        self.save()
