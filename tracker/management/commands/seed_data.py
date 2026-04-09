"""
Management command to seed sample productivity data for testing
Usage: python manage.py seed_data --username=<username>
"""

import random
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tracker.models import (
    ProductivityLog, PomodoroSession, UserGoal,
    Habit, HabitLog, StreakTracker
)


class Command(BaseCommand):
    help = 'Seeds sample productivity data for a test user'

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, default='demo',
                            help='Username to seed data for (creates if not exists)')
        parser.add_argument('--days', type=int, default=90,
                            help='Number of days of data to generate')

    def handle(self, *args, **options):
        username = options['username']
        days = options['days']

        # Create or get user
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': f'{username}@focusgrid.pro',
                'password': 'pbkdf2_sha256$'  # Will be reset
            }
        )
        if created:
            user.set_password('demo1234')
            user.save()
            self.stdout.write(f'✅ Created user: {username} (password: demo1234)')
        else:
            self.stdout.write(f'ℹ️  Using existing user: {username}')

        # Create goal
        UserGoal.objects.get_or_create(
            user=user,
            defaults={'daily_hours_goal': 6, 'daily_tasks_goal': 8}
        )

        # Create habits
        habits_data = [
            ('💻', 'Coding'), ('📚', 'Reading'), ('🏃', 'Exercise'),
            ('🧘', 'Meditation'), ('✍️', 'Writing')
        ]
        habits = []
        for icon, name in habits_data:
            habit, _ = Habit.objects.get_or_create(user=user, name=name, defaults={'icon': icon})
            habits.append(habit)

        # Clear existing data
        ProductivityLog.objects.filter(user=user).delete()
        PomodoroSession.objects.filter(user=user).delete()

        # Generate logs for past N days
        today = date.today()
        logs_created = 0

        for i in range(days, -1, -1):
            d = today - timedelta(days=i)

            # Skip ~20% of days randomly (simulates weekends/off days)
            if random.random() < 0.2:
                continue

            # Generate realistic-looking data with some variation
            base_hours = random.gauss(5, 2)  # Normal distribution around 5h
            hours = max(0.5, min(12, round(base_hours * 2) / 2))  # 0.5 increments

            base_tasks = random.gauss(6, 3)
            tasks = max(1, min(20, int(base_tasks)))

            log = ProductivityLog.objects.create(
                user=user,
                date=d,
                hours_worked=hours,
                tasks_completed=tasks,
                notes=random.choice([
                    f'Focused session on project work',
                    f'Good day - shipped {tasks} features',
                    f'Teams calls took some time but got stuff done',
                    f'Deep work day',
                    '',
                ])
            )
            logs_created += 1

            # Add some Pomodoros
            for _ in range(random.randint(0, 4)):
                PomodoroSession.objects.create(user=user, date=d, duration_minutes=25)

            # Log some habits
            for habit in habits:
                if random.random() > 0.35:  # ~65% completion rate
                    HabitLog.objects.get_or_create(
                        habit=habit, date=d,
                        defaults={'completed': True}
                    )

        # Update streak
        streak, _ = StreakTracker.objects.get_or_create(user=user)
        streak.update_streak()

        self.stdout.write(self.style.SUCCESS(
            f'\n🎉 Seed complete!\n'
            f'   User: {username}\n'
            f'   Password: demo1234\n'
            f'   Logs created: {logs_created}\n'
            f'   Habits: {len(habits)}\n'
            f'   Current streak: {streak.current_streak} days\n'
            f'\n   👉 Login at http://127.0.0.1:8000/accounts/login/'
        ))
