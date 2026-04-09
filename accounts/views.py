"""
Accounts App - Views
Handles user registration, login, logout, and profile
"""

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from tracker.models import UserGoal, Habit


def register_view(request):
    """Handle user registration"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        # Validation
        if not username or not email or not password1:
            messages.error(request, 'All fields are required.')
            return render(request, 'accounts/register.html')

        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/register.html')

        if len(password1) < 8:
            messages.error(request, 'Password must be at least 8 characters.')
            return render(request, 'accounts/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return render(request, 'accounts/register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'accounts/register.html')

        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )

        # Create default habits for new user
        default_habits = ['💻 Coding', '📚 Reading', '🏃 Exercise', '🧘 Meditation']
        for habit_name in default_habits:
            Habit.objects.create(user=user, name=habit_name)

        # Create default goal
        UserGoal.objects.create(
            user=user,
            daily_hours_goal=6,
            daily_tasks_goal=5
        )

        login(request, user)
        messages.success(request, f'Welcome to FocusGrid Pro, {username}! 🎉')
        return redirect('dashboard')

    return render(request, 'accounts/register.html')


def login_view(request):
    """Handle user login"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}! 🚀')
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid credentials. Please try again.')

    return render(request, 'accounts/login.html')


def logout_view(request):
    """Handle user logout"""
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been logged out.')
        return redirect('landing')
    return redirect('landing')


@login_required
def profile_view(request):
    """User profile page"""
    from tracker.models import ProductivityLog
    from django.db.models import Sum, Count
    from datetime import date, timedelta

    logs = ProductivityLog.objects.filter(user=request.user)
    total_hours = logs.aggregate(Sum('hours_worked'))['hours_worked__sum'] or 0
    total_tasks = logs.aggregate(Sum('tasks_completed'))['tasks_completed__sum'] or 0
    total_days = logs.values('date').distinct().count()

    context = {
        'total_hours': round(total_hours, 1),
        'total_tasks': total_tasks,
        'total_days': total_days,
    }
    return render(request, 'accounts/profile.html', context)
