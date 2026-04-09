"""
Tracker App - Views
Handles all productivity tracking features including logs, heatmap, habits, and AI insights
"""

import json
from datetime import date, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Sum, Avg, Count
from django.utils import timezone

from .models import (
    ProductivityLog, PomodoroSession, UserGoal,
    Habit, HabitLog, StreakTracker
)


def landing(request):
    """Public landing page"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing.html')


@login_required
def log_productivity(request):
    """Log or update today's productivity"""
    today = date.today()
    log, created = ProductivityLog.objects.get_or_create(
        user=request.user,
        date=today,
        defaults={'hours_worked': 0, 'tasks_completed': 0}
    )

    if request.method == 'POST':
        try:
            hours = float(request.POST.get('hours_worked', 0))
            tasks = int(request.POST.get('tasks_completed', 0))
            notes = request.POST.get('notes', '').strip()

            # Validate
            hours = max(0, min(24, hours))
            tasks = max(0, tasks)

            log.hours_worked = hours
            log.tasks_completed = tasks
            log.notes = notes
            log.save()

            # Update streak
            streak, _ = StreakTracker.objects.get_or_create(user=request.user)
            streak.update_streak()

            messages.success(request, f'✅ Logged: {hours}h worked, {tasks} tasks completed!')
            return redirect('dashboard')
        except (ValueError, TypeError):
            messages.error(request, 'Invalid input. Please enter valid numbers.')

    return render(request, 'tracker/log.html', {'log': log, 'today': today})


@login_required
def edit_log(request, pk):
    """Edit a past productivity log"""
    log = get_object_or_404(ProductivityLog, pk=pk, user=request.user)

    if request.method == 'POST':
        try:
            hours = float(request.POST.get('hours_worked', 0))
            tasks = int(request.POST.get('tasks_completed', 0))
            log.hours_worked = max(0, min(24, hours))
            log.tasks_completed = max(0, tasks)
            log.notes = request.POST.get('notes', '').strip()
            log.save()

            # Update streak
            streak, _ = StreakTracker.objects.get_or_create(user=request.user)
            streak.update_streak()

            messages.success(request, 'Log updated successfully!')
            return redirect('dashboard')
        except (ValueError, TypeError):
            messages.error(request, 'Invalid input.')

    return render(request, 'tracker/log.html', {'log': log, 'editing': True})


@login_required
def delete_log(request, pk):
    """Delete a productivity log"""
    log = get_object_or_404(ProductivityLog, pk=pk, user=request.user)
    if request.method == 'POST':
        log.delete()
        messages.success(request, 'Log deleted.')
    return redirect('dashboard')


@login_required
def heatmap_view(request):
    """Full heatmap page"""
    return render(request, 'tracker/heatmap.html')


@login_required
def heatmap_data_api(request):
    """
    Returns heatmap data as JSON for Cal-Heatmap
    Format: [{date: 'YYYY-MM-DD', value: score}, ...]
    """
    # Get last 365 days of data
    one_year_ago = date.today() - timedelta(days=365)
    logs = ProductivityLog.objects.filter(
        user=request.user,
        date__gte=one_year_ago
    ).values('date', 'hours_worked', 'tasks_completed')

    data = []
    for log in logs:
        score = (log['hours_worked'] * 2) + (log['tasks_completed'] * 3)
        data.append({
            'date': log['date'].strftime('%Y-%m-%d'),
            'value': round(score, 1)
        })

    return JsonResponse({'data': data})


@login_required
@require_POST
def log_pomodoro(request):
    """Log a completed Pomodoro session"""
    try:
        data = json.loads(request.body)
        duration = int(data.get('duration', 25))

        session = PomodoroSession.objects.create(
            user=request.user,
            duration_minutes=duration,
            completed=True
        )

        # Auto-add 0.5 hours to today's log for each Pomodoro
        today_log, _ = ProductivityLog.objects.get_or_create(
            user=request.user,
            date=date.today(),
            defaults={'hours_worked': 0, 'tasks_completed': 0}
        )
        today_log.hours_worked += round(duration / 60, 2)
        today_log.save()

        # Update streak
        streak, _ = StreakTracker.objects.get_or_create(user=request.user)
        streak.update_streak()

        return JsonResponse({
            'success': True,
            'message': f'🍅 Pomodoro logged! +{round(duration/60, 2)}h added',
            'total_hours': round(today_log.hours_worked, 2)
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@require_POST
def toggle_habit(request):
    """Toggle a habit completion for today"""
    try:
        data = json.loads(request.body)
        habit_id = int(data.get('habit_id'))
        habit = get_object_or_404(Habit, id=habit_id, user=request.user)

        habit_log, created = HabitLog.objects.get_or_create(
            habit=habit,
            date=date.today()
        )
        habit_log.completed = not habit_log.completed
        habit_log.save()

        return JsonResponse({
            'success': True,
            'completed': habit_log.completed,
            'message': f'{"✅" if habit_log.completed else "⬜"} {habit.name}'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@require_POST
def add_habit(request):
    """Add a new habit"""
    try:
        data = json.loads(request.body)
        name = data.get('name', '').strip()
        icon = data.get('icon', '✅').strip()

        if not name:
            return JsonResponse({'success': False, 'error': 'Name is required.'}, status=400)

        if Habit.objects.filter(user=request.user).count() >= 10:
            return JsonResponse({'success': False, 'error': 'Max 10 habits allowed.'}, status=400)

        habit = Habit.objects.create(user=request.user, name=name, icon=icon)
        return JsonResponse({
            'success': True,
            'habit': {'id': habit.id, 'name': habit.name, 'icon': habit.icon}
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@login_required
def delete_habit(request, pk):
    """Delete a habit"""
    if request.method == 'DELETE':
        habit = get_object_or_404(Habit, pk=pk, user=request.user)
        habit.delete()
        return JsonResponse({'success': True})
    return JsonResponse({'success': False}, status=405)


@login_required
@require_POST
def update_goals(request):
    """Update user's productivity goals"""
    try:
        data = json.loads(request.body)
        goal, _ = UserGoal.objects.get_or_create(user=request.user)
        goal.daily_hours_goal = float(data.get('daily_hours', goal.daily_hours_goal))
        goal.daily_tasks_goal = int(data.get('daily_tasks', goal.daily_tasks_goal))
        goal.weekly_hours_goal = float(data.get('weekly_hours', goal.weekly_hours_goal))
        goal.save()
        return JsonResponse({'success': True, 'message': '🎯 Goals updated!'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
def weekly_chart_data(request):
    """Return last 7 days productivity data for charts"""
    today = date.today()
    dates = [today - timedelta(days=i) for i in range(6, -1, -1)]
    start = dates[0]

    # Single query for all 7 days
    logs_qs = ProductivityLog.objects.filter(
        user=request.user, date__gte=start, date__lte=today
    )
    logs_map = {log.date: log for log in logs_qs}

    labels = []
    hours_data = []
    tasks_data = []
    scores_data = []

    for d in dates:
        log = logs_map.get(d)
        labels.append(d.strftime('%a'))
        hours_data.append(log.hours_worked if log else 0)
        tasks_data.append(log.tasks_completed if log else 0)
        score = ((log.hours_worked * 2) + (log.tasks_completed * 3)) if log else 0
        scores_data.append(round(score, 1))

    return JsonResponse({
        'labels': labels,
        'hours': hours_data,
        'tasks': tasks_data,
        'scores': scores_data
    })


@login_required
def monthly_chart_data(request):
    """Return last 30 days performance data"""
    today = date.today()
    thirty_days_ago = today - timedelta(days=29)

    logs = ProductivityLog.objects.filter(
        user=request.user,
        date__gte=thirty_days_ago
    ).order_by('date')

    labels = []
    scores = []

    for log in logs:
        labels.append(log.date.strftime('%d %b'))
        score = (log.hours_worked * 2) + (log.tasks_completed * 3)
        scores.append(round(score, 1))

    return JsonResponse({'labels': labels, 'scores': scores})


@login_required
def ai_insights(request):
    """
    AI Insights engine - analyzes user data and generates productivity suggestions
    """
    thirty_days_ago = date.today() - timedelta(days=30)
    logs = ProductivityLog.objects.filter(
        user=request.user,
        date__gte=thirty_days_ago,
        hours_worked__gt=0
    )

    if not logs.exists():
        return JsonResponse({
            'insights': [
                {
                    'type': 'welcome',
                    'icon': '🚀',
                    'title': 'Get Started!',
                    'message': 'Start logging your work sessions to unlock AI-powered insights and personalized productivity tips.',
                    'priority': 'high'
                }
            ]
        })

    # Calculate metrics
    avg_hours = logs.aggregate(Avg('hours_worked'))['hours_worked__avg'] or 0
    avg_tasks = logs.aggregate(Avg('tasks_completed'))['tasks_completed__avg'] or 0
    total_logs = logs.count()
    max_hours = max(log.hours_worked for log in logs)

    # Streak data
    streak_obj = StreakTracker.objects.filter(user=request.user).first()
    current_streak = streak_obj.current_streak if streak_obj else 0

    insights = []

    # Rule-based AI analysis
    if avg_hours < 2:
        insights.append({
            'type': 'warning',
            'icon': '⚡',
            'title': 'Increase Focus Time',
            'message': f'Your average is {avg_hours:.1f}h/day. Top performers work 4-6 hours in deep focus. Try scheduling dedicated focus blocks.',
            'priority': 'high'
        })
    elif avg_hours >= 2 and avg_hours < 4:
        insights.append({
            'type': 'improvement',
            'icon': '📈',
            'title': 'Building Momentum',
            'message': f'You\'re averaging {avg_hours:.1f}h/day. You\'re on the right track! Try adding one more focused hour to break into the next tier.',
            'priority': 'medium'
        })
    else:
        insights.append({
            'type': 'success',
            'icon': '🏆',
            'title': 'Strong Focus Habits',
            'message': f'Excellent! You\'re averaging {avg_hours:.1f}h/day. You\'re in the top 20% of productive users. Focus on task quality now.',
            'priority': 'low'
        })

    if avg_tasks < 3:
        insights.append({
            'type': 'tip',
            'icon': '✅',
            'title': 'Boost Task Completion',
            'message': f'You\'re completing {avg_tasks:.1f} tasks/day on average. Try breaking big tasks into smaller, actionable steps to increase your count.',
            'priority': 'medium'
        })
    elif avg_tasks >= 8:
        insights.append({
            'type': 'warning',
            'icon': '🎯',
            'title': 'Quality Over Quantity',
            'message': f'You\'re completing {avg_tasks:.1f} tasks/day. Consider focusing on fewer, higher-impact tasks for maximum results.',
            'priority': 'low'
        })

    if current_streak == 0:
        insights.append({
            'type': 'streak',
            'icon': '🔥',
            'title': 'Start Your Streak!',
            'message': 'Log activity today to start a streak. Even 30 minutes counts. Consistency beats intensity every time.',
            'priority': 'high'
        })
    elif current_streak >= 7:
        insights.append({
            'type': 'streak',
            'icon': '🔥',
            'title': f'{current_streak}-Day Streak!',
            'message': f'Incredible! {current_streak} consecutive days of productivity. You\'re building a powerful habit loop. Keep it going!',
            'priority': 'low'
        })
    elif current_streak >= 3:
        insights.append({
            'type': 'streak',
            'icon': '⚡',
            'title': f'{current_streak}-Day Streak',
            'message': f'Great momentum with {current_streak} days in a row! You\'re {7 - current_streak} days away from a week-long streak.',
            'priority': 'medium'
        })

    # Efficiency insight
    if total_logs >= 7:
        efficiency = avg_tasks / max(avg_hours, 0.1)
        if efficiency < 1:
            insights.append({
                'type': 'tip',
                'icon': '🧠',
                'title': 'Improve Task Efficiency',
                'message': 'Your tasks-per-hour ratio is low. Try time-boxing: assign specific time limits to each task to sharpen focus.',
                'priority': 'medium'
            })

    # Peak performance day analysis
    best_log = logs.order_by('-hours_worked').first()
    if best_log:
        best_day = best_log.date.strftime('%A')
        insights.append({
            'type': 'pattern',
            'icon': '📅',
            'title': f'{best_day} is Your Power Day',
            'message': f'Your best performance tends to happen on {best_day}s. Schedule your most important work for this day.',
            'priority': 'low'
        })

    # Sort by priority
    priority_order = {'high': 0, 'medium': 1, 'low': 2}
    insights.sort(key=lambda x: priority_order.get(x['priority'], 3))

    return JsonResponse({'insights': insights[:5]})  # Return top 5 insights
