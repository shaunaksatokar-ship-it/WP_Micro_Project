"""
Dashboard App - Views
Provides the main dashboard with all productivity data
"""

from datetime import date, timedelta
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Avg, Count, F, FloatField, ExpressionWrapper

from tracker.models import (
    ProductivityLog, PomodoroSession, UserGoal,
    Habit, HabitLog, StreakTracker
)


@login_required
def dashboard(request):
    """Main dashboard view - aggregates all user data"""
    user = request.user
    today = date.today()
    thirty_days_ago = today - timedelta(days=30)
    seven_days_ago = today - timedelta(days=7)

    # Today's log
    today_log = ProductivityLog.objects.filter(user=user, date=today).first()

    # All-time stats
    all_logs = ProductivityLog.objects.filter(user=user)
    total_hours = all_logs.aggregate(Sum('hours_worked'))['hours_worked__sum'] or 0
    total_tasks = all_logs.aggregate(Sum('tasks_completed'))['tasks_completed__sum'] or 0
    score_expr = ExpressionWrapper(
        F('hours_worked') * 2 + F('tasks_completed') * 3,
        output_field=FloatField()
    )
    total_score = all_logs.aggregate(total=Sum(score_expr))['total'] or 0
    total_days = all_logs.values('date').distinct().count()

    # This week's stats
    week_logs = ProductivityLog.objects.filter(user=user, date__gte=seven_days_ago)
    week_hours = week_logs.aggregate(Sum('hours_worked'))['hours_worked__sum'] or 0
    week_tasks = week_logs.aggregate(Sum('tasks_completed'))['tasks_completed__sum'] or 0

    # This month's stats
    month_logs = ProductivityLog.objects.filter(user=user, date__gte=thirty_days_ago)
    month_hours = month_logs.aggregate(Sum('hours_worked'))['hours_worked__sum'] or 0

    # Streak
    streak_obj, _ = StreakTracker.objects.get_or_create(user=user)
    streak_obj.update_streak()

    # Goals
    goal_obj, _ = UserGoal.objects.get_or_create(
        user=user,
        defaults={'daily_hours_goal': 6, 'daily_tasks_goal': 5}
    )
    goal_completion = goal_obj.get_today_completion()

    # Habits for today
    habits = Habit.objects.filter(user=user, is_active=True)
    habits_with_status = []
    for habit in habits:
        habit_log = HabitLog.objects.filter(habit=habit, date=today).first()
        habits_with_status.append({
            'id': habit.id,
            'name': habit.name,
            'icon': habit.icon,
            'completed': habit_log.completed if habit_log else False
        })

    habits_completed = sum(1 for h in habits_with_status if h['completed'])
    habits_total = len(habits_with_status)

    # Pomodoro sessions today
    pomodoro_today = PomodoroSession.objects.filter(user=user, date=today).count()

    # Recent logs for history
    recent_logs = ProductivityLog.objects.filter(user=user).order_by('-date')[:7]

    # Today's productivity score
    today_score = 0
    if today_log:
        today_score = (today_log.hours_worked * 2) + (today_log.tasks_completed * 3)

    context = {
        'user': user,
        'today': today,
        'today_log': today_log,
        'today_score': round(today_score, 1),

        # Overall stats
        'total_hours': round(total_hours, 1),
        'total_tasks': total_tasks,
        'total_score': round(total_score, 1),
        'total_days': total_days,

        # Weekly stats
        'week_hours': round(week_hours, 1),
        'week_tasks': week_tasks,

        # Monthly stats
        'month_hours': round(month_hours, 1),

        # Streak
        'current_streak': streak_obj.current_streak,
        'longest_streak': streak_obj.longest_streak,

        # Goals
        'goal': goal_obj,
        'goal_completion': goal_completion,

        # Habits
        'habits': habits_with_status,
        'habits_completed': habits_completed,
        'habits_total': habits_total,

        # Pomodoro
        'pomodoro_today': pomodoro_today,

        # Recent activity
        'recent_logs': recent_logs,
    }

    return render(request, 'dashboard/dashboard.html', context)


@login_required
def history(request):
    """Full productivity history"""
    logs = ProductivityLog.objects.filter(
        user=request.user
    ).order_by('-date')[:60]

    logs_with_scores = []
    for log in logs:
        score = (log.hours_worked * 2) + (log.tasks_completed * 3)
        logs_with_scores.append({
            'log': log,
            'score': round(score, 1)
        })

    context = {'logs_with_scores': logs_with_scores}
    return render(request, 'dashboard/history.html', context)
