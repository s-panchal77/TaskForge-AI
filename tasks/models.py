from django.db import models
from django.contrib.auth.models import User

# This is our main Task model - it defines what data we store for each task
class Task(models.Model):
    # Priority choices - user can select High, Medium, or Low
    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]
    
    # Status choices - tracks if task is pending, in progress, or done
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]
    
    # Each task belongs to a user (who created it)
    # on_delete=models.CASCADE means: if user is deleted, delete their tasks too
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    
    # Task title - maximum 200 characters
    title = models.CharField(max_length=200)
    
    # Task description - optional (blank=True), can be long text
    description = models.TextField(blank=True, null=True)
    
    # Priority - defaults to 'medium' if not specified
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    
    # Status - defaults to 'pending' when task is created
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Due date - optional, user can leave it empty
    due_date = models.DateTimeField(null=True, blank=True)
    
    # AI-suggested priority (from Feature 2)
    # This stores what AI thinks the priority should be
    suggested_priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, blank=True, null=True)
    
    # AI confidence score (0-100) - how confident is the AI in its suggestion?
    confidence_score = models.IntegerField(default=0)
    
    # AI reasoning - why did it suggest this priority?
    suggestion_reason = models.TextField(blank=True, null=True)
    
    # Original NLP input (from Feature 1)
    # Stores what user typed: "Submit report by Friday 5pm high priority"
    nlp_input = models.TextField(blank=True, null=True)
    
    # Timestamps - Django auto-fills these
    created_at = models.DateTimeField(auto_now_add=True)  # Set once when created
    updated_at = models.DateTimeField(auto_now=True)      # Updates every time task is saved
    
    # This method controls how tasks appear in admin panel and when printed
    def __str__(self):
        return self.title
    
    # Default ordering - newest tasks first
    class Meta:
        ordering = ['-created_at']  # The minus sign means "descending order"