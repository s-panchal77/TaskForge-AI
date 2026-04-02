from django.contrib import admin
from .models import Task

# Register the Task model so it appears in Django admin panel
# This lets us view, add, edit, and delete tasks through the admin interface
@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    # Columns to display in the task list
    list_display = ['title', 'user', 'priority', 'status', 'due_date', 'created_at']
    
    # Add filters in the right sidebar
    list_filter = ['priority', 'status', 'created_at']
    
    # Add search functionality
    search_fields = ['title', 'description']
    
    # Fields that are read-only (can't be edited)
    readonly_fields = ['created_at', 'updated_at']