from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Q
from .models import Task

# NLP Parser
from django.http import JsonResponse
from .nlp_parser import parse_task_from_nlp
import json

# Priority Engine
from .priority_engine import suggest_priority_for_task

# Task Breakdown
from .breakdown_service import generate_task_breakdown
import re

# ============================================
# AUTHENTICATION VIEWS
# ============================================

def register_view(request):
    """
    User registration view with MANDATORY email
    - Shows registration form
    - Validates email is provided
    - Creates new user account
    - Auto-logs in user after registration
    """
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        email = request.POST.get('email', '').strip()
        
        # Validate email is provided
        if not email:
            messages.error(request, 'Email address is required for password recovery.')
            return render(request, 'registration/register.html', {'form': form})
        
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, 'This email is already registered. Please use a different email or login.')
            return render(request, 'registration/register.html', {'form': form})
        
        if form.is_valid():
            # Create the user
            user = form.save(commit=False)
            user.email = email  # Save the email
            user.save()
            
            # Auto-login the new user
            login(request, user)
            messages.success(request, f'Welcome {user.username}! Your account has been created successfully.')
            return redirect('task_list')
    else:
        form = UserCreationForm()
    
    return render(request, 'registration/register.html', {'form': form})


# ============================================
# TASK CRUD VIEWS
# ============================================

# List task
@login_required
def task_list_view(request):
    """
    Display all tasks for the logged-in user
    - Shows task statistics
    - Generates AI priority suggestions for tasks
    """
    # Get only the current user's tasks
    tasks = Task.objects.filter(user=request.user)
    
    # Generate AI suggestions for tasks that don't have them
    for task in tasks:
        if not task.suggested_priority:
            suggestion = suggest_priority_for_task(task)
            task.suggested_priority = suggestion['priority']
            task.confidence_score = suggestion['confidence']
            task.suggestion_reason = suggestion['reason']
            task.save()
    
    # Calculate statistics
    total_tasks = tasks.count()
    pending_tasks = tasks.filter(status='pending').count()
    inprogress_tasks = tasks.filter(status='in_progress').count()
    completed_tasks = tasks.filter(status='completed').count()
    
    context = {
        'tasks': tasks,
        'total_tasks': total_tasks,
        'pending_tasks': pending_tasks,
        'inprogress_tasks': inprogress_tasks,
        'completed_tasks': completed_tasks,
    }
    
    return render(request, 'tasks/task_list.html', context)


# Create task
@login_required
def task_create_view(request):
    """
    Create a new task
    - Supports both NLP input and manual form entry
    - Saves nlp_input if provided
    """
    if request.method == 'POST':
        # Get data from form
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        priority = request.POST.get('priority', 'medium')
        status = request.POST.get('status', 'pending')
        due_date = request.POST.get('due_date')
        nlp_input = request.POST.get('nlp_input', '')  # NEW: Save NLP input
        
        # Create the task
        task = Task.objects.create(
            user=request.user,
            title=title,
            description=description,
            priority=priority,
            status=status,
            due_date=due_date if due_date else None,
            nlp_input=nlp_input,  # NEW: Save original NLP text
        )
        
        messages.success(request, f'Task "{task.title}" created successfully! 🎉')
        return redirect('task_list')
    
    # If GET request, show empty form
    return render(request, 'tasks/task_form.html', {})


# Update task
@login_required
def task_update_view(request, pk):
    """
    Update an existing task
    - Shows pre-filled form with task data
    - Updates task in database
    - Only allows editing user's own tasks
    """
    # Get the task or return 404 if not found
    # Also ensures task belongs to current user
    task = get_object_or_404(Task, pk=pk, user=request.user)
    
    if request.method == 'POST':
        # Update task fields
        task.title = request.POST.get('title')
        task.description = request.POST.get('description', '')
        task.priority = request.POST.get('priority', 'medium')
        task.status = request.POST.get('status', 'pending')
        due_date = request.POST.get('due_date')
        task.due_date = due_date if due_date else None
        
        task.save()
        
        messages.success(request, f'Task "{task.title}" updated successfully!')
        return redirect('task_list')
    
    # If GET request, show form with existing data
    context = {
        'form': {'instance': task},  # Pass task to template
        'task': task,
    }
    return render(request, 'tasks/task_form.html', context)


# Delete task
@login_required
def task_delete_view(request, pk):
    """
    Delete a task
    - Shows confirmation page
    - Deletes task from database
    - Only allows deleting user's own tasks
    """
    task = get_object_or_404(Task, pk=pk, user=request.user)
    
    if request.method == 'POST':
        task_title = task.title
        task.delete()
        messages.success(request, f'Task "{task_title}" deleted successfully!')
        return redirect('task_list')
    
    # If GET request, show confirmation page
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


# Apply AI suggestion
@login_required
def apply_suggestion_view(request, pk):
    """
    Apply AI priority suggestion to a task
    Updates task priority to match AI suggestion
    """
    task = get_object_or_404(Task, pk=pk, user=request.user)
    
    if request.method == 'POST':
        if task.suggested_priority:
            old_priority = task.priority
            task.priority = task.suggested_priority
            task.save()
            
            messages.success(
                request,
                f'Priority updated from {old_priority.capitalize()} to {task.priority.capitalize()} based on AI suggestion! 🤖'
            )
        else:
            messages.warning(request, 'No AI suggestion available for this task.')
        
        return redirect('task_list')
    
    return redirect('task_list')

# Task Breakdown
@login_required
def task_breakdown_view(request, pk):
    """
    Generate AI-powered subtask breakdown
    Shows breakdown interface and generates subtasks
    """
    task = get_object_or_404(Task, pk=pk, user=request.user)
    
    breakdown = None
    
    if request.method == 'POST':
        # Generate breakdown
        try:
            breakdown = generate_task_breakdown(task)
            messages.info(
                request,
                f'Generated {len(breakdown["subtasks"])} subtasks using {breakdown["method"].upper()} method!'
            )
        except Exception as e:
            messages.error(request, f'Failed to generate breakdown: {str(e)}')
    
    context = {
        'task': task,
        'breakdown': breakdown,
    }
    
    return render(request, 'tasks/task_breakdown.html', context)

# Create Subtasks
@login_required
def create_subtasks_view(request, pk):
    """
    Create actual tasks from selected subtasks
    """
    task = get_object_or_404(Task, pk=pk, user=request.user)
    
    if request.method == 'POST':
        selected_subtasks = request.POST.getlist('selected_subtasks')
        
        if not selected_subtasks:
            messages.warning(request, 'No subtasks selected!')
            return redirect('task_breakdown', pk=pk)
        
        # Create tasks from selected subtasks
        created_count = 0
        for subtask_text in selected_subtasks:
            # Remove the number prefix if exists (e.g., "1. Research" -> "Research")
            clean_title = re.sub(r'^\d+\.\s*', '', subtask_text).strip()
            
            Task.objects.create(
                user=request.user,
                title=clean_title,
                description=f'Subtask of: {task.title}',
                priority=task.priority,  # Inherit priority from parent
                status='pending',
                due_date=task.due_date,  # Inherit due date from parent
            )
            created_count += 1
        
        messages.success(
            request,
            f'✅ Created {created_count} new task(s) from breakdown! Check your task list.'
        )
        return redirect('task_list')
    
    return redirect('task_breakdown', pk=pk)

# ============================================
# NLP PARSER VIEW
# ============================================

def parse_nlp_view(request):
    """
    AJAX endpoint for parsing natural language task input
    Receives text, returns parsed title, priority, due_date
    """
    if request.method == 'POST':
        nlp_text = request.POST.get('nlp_text', '').strip()
        
        if not nlp_text:
            return JsonResponse({'success': False, 'error': 'No text provided'})
        
        try:
            # Parse the text using NLP
            parsed_data = parse_task_from_nlp(nlp_text)
            
            # Format due_date for JavaScript (ISO format)
            due_date_formatted = None
            if parsed_data['due_date']:
                due_date_formatted = parsed_data['due_date'].strftime('%Y-%m-%dT%H:%M')
            
            return JsonResponse({
                'success': True,
                'title': parsed_data['title'],
                'priority': parsed_data['priority'],
                'due_date': due_date_formatted,
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})