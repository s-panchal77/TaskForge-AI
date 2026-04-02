from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from tasks.models import Task
from datetime import datetime, timedelta
import random


class Command(BaseCommand):
    help = 'Creates demo data for testing'
    
    def handle(self, *args, **kwargs):
        # Create demo user if doesn't exist
        username = 'demo'
        if User.objects.filter(username=username).exists():
            user = User.objects.get(username=username)
            self.stdout.write(self.style.WARNING(f'User "{username}" already exists'))
        else:
            user = User.objects.create_user(
                username=username,
                email='demo@example.com',
                password='demo123456'
            )
            self.stdout.write(self.style.SUCCESS(f'Created user: {username} / demo123456'))
        
        # Delete existing tasks for clean demo
        Task.objects.filter(user=user).delete()
        
        # Demo tasks
        demo_tasks = [
            {
                'title': 'Submit quarterly report by Friday',
                'description': 'Compile Q1 2026 sales data and create presentation',
                'priority': 'high',
                'status': 'in_progress',
                'nlp_input': 'Submit quarterly report by Friday urgent',
                'due_date': datetime.now() + timedelta(days=2),
            },
            {
                'title': 'Fix login bug',
                'description': 'Users unable to login with special characters in password',
                'priority': 'high',
                'status': 'pending',
                'nlp_input': 'Fix login bug asap',
                'due_date': datetime.now() + timedelta(days=1),
            },
            {
                'title': 'Review code next week',
                'description': 'Code review for new authentication system',
                'priority': 'medium',
                'status': 'pending',
                'nlp_input': 'Review code next week',
                'due_date': datetime.now() + timedelta(days=7),
            },
            {
                'title': 'Maybe update docs sometime',
                'description': 'Update API documentation when you have time',
                'priority': 'low',
                'status': 'pending',
                'nlp_input': 'Maybe update docs sometime',
                'due_date': None,
            },
            {
                'title': 'Meeting with client pm',
                'description': 'Discuss project requirements and timeline',
                'priority': 'medium',
                'status': 'pending',
                'nlp_input': 'Meeting with client on Monday 2pm important',
                'due_date': datetime.now() + timedelta(days=1),
            },
            {
                'title': 'Buy groceries',
                'description': 'Milk, eggs, bread, vegetables',
                'priority': 'medium',
                'status': 'completed',
                'nlp_input': 'Buy groceries next week',
                'due_date': datetime.now() - timedelta(days=1),
            },
        ]
        
        # Create tasks
        for task_data in demo_tasks:
            task = Task.objects.create(user=user, **task_data)
            self.stdout.write(self.style.SUCCESS(f'Created task: {task.title}'))
        
        self.stdout.write(self.style.SUCCESS(f'\n✅ Demo data created successfully!'))
        self.stdout.write(self.style.SUCCESS(f'Login with: {username} / demo123456'))