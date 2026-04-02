from django.apps import AppConfig


class TasksConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tasks'
    
    def ready(self):
        """
        Run when Django starts
        Optionally pre-load AI model for faster first use
        """
        # Uncomment below to pre-load AI model on startup
        # Warning: Increases startup time by ~5 seconds
        
        # from .breakdown_service import warmup_ai_model
        # import threading
        # threading.Thread(target=warmup_ai_model).start()
        pass