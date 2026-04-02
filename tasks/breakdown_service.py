from transformers import pipeline
import re
import logging

# Set up logging
logger = logging.getLogger(__name__)

class TaskBreakdownService:
    """
    AI-Powered Task Breakdown Service
    Generates actionable subtasks using GPT-2 model
    Includes fallback templates when AI fails
    """
    
    # Lazy-loaded model (only loads when first needed)
    _generator = None
    
    # Template-based fallback for common task types
    TASK_TEMPLATES = {
        'report': [
            'Research and gather information',
            'Create outline and structure',
            'Write first draft',
            'Review and edit content',
            'Finalize and format document',
            'Submit or deliver report'
        ],
        'meeting': [
            'Prepare agenda and topics',
            'Invite participants',
            'Gather necessary materials',
            'Attend the meeting',
            'Take notes and action items',
            'Send follow-up summary'
        ],
        'code': [
            'Understand requirements',
            'Design solution architecture',
            'Write code implementation',
            'Write unit tests',
            'Review and debug',
            'Deploy or merge changes'
        ],
        'bug': [
            'Reproduce the bug',
            'Identify root cause',
            'Design fix approach',
            'Implement the fix',
            'Test the solution',
            'Deploy to production'
        ],
        'design': [
            'Research and gather inspiration',
            'Create wireframes or mockups',
            'Get feedback from stakeholders',
            'Refine design based on feedback',
            'Create final deliverables',
            'Hand off to development team'
        ],
        'research': [
            'Define research questions',
            'Identify information sources',
            'Collect and review data',
            'Analyze findings',
            'Summarize key insights',
            'Present or document results'
        ],
        'generic': [
            'Plan and prepare',
            'Start the work',
            'Review progress',
            'Make necessary adjustments',
            'Complete the task',
            'Verify and confirm completion'
        ]
    }
    
    @classmethod
    def get_generator(cls):
        """
        Lazy-load the AI model (only loads once when needed)
        Returns:
            pipeline: Hugging Face text generation pipeline
        """
        if cls._generator is None:
            try:
                logger.info("Loading AI model (distilgpt2)...")
                cls._generator = pipeline(
                    'text-generation',
                    model='distilgpt2',
                    max_length=100,
                    num_return_sequences=1,
                    temperature=0.7,
                    pad_token_id=50256  # Prevent warnings
                )
                logger.info("✅ AI model loaded successfully!")
            except Exception as e:
                logger.error(f"Failed to load AI model: {e}")
                cls._generator = None
        return cls._generator
    
    @staticmethod
    def detect_task_type(title, description=''):
        """
        Detect task type from title and description
        Args:
            title (str): Task title
            description (str): Task description
        Returns:
            str: Detected task type
        """
        combined_text = f"{title} {description}".lower()
        
        # Check for keywords in order of specificity
        if any(word in combined_text for word in ['report', 'document', 'write', 'draft']):
            return 'report'
        elif any(word in combined_text for word in ['meeting', 'call', 'discuss', 'presentation']):
            return 'meeting'
        elif any(word in combined_text for word in ['code', 'develop', 'implement', 'program', 'feature']):
            return 'code'
        elif any(word in combined_text for word in ['bug', 'fix', 'error', 'issue', 'debug']):
            return 'bug'
        elif any(word in combined_text for word in ['design', 'mockup', 'wireframe', 'ui', 'ux']):
            return 'design'
        elif any(word in combined_text for word in ['research', 'investigate', 'study', 'analyze']):
            return 'research'
        else:
            return 'generic'
    
    @classmethod
    def generate_with_ai(cls, task_title, task_description=''):
        """
        Generate subtasks using AI (GPT-2)
        Args:
            task_title (str): Task title
            task_description (str): Task description
        Returns:
            list: Generated subtasks or None if failed
        """
        try:
            generator = cls.get_generator()
            if generator is None:
                return None
            
            # Create prompt for AI
            prompt = f"Task: {task_title}\nBreak this task into steps:\n1."
            
            # Generate text
            result = generator(prompt, max_length=150, num_return_sequences=1)
            generated_text = result[0]['generated_text']
            
            # Extract steps from generated text
            steps = cls._extract_steps_from_text(generated_text)
            
            # Clean and validate steps
            if steps and len(steps) >= 3:
                return steps[:6]  # Return max 6 steps
            
            return None
            
        except Exception as e:
            logger.error(f"AI generation failed: {e}")
            return None
    
    @staticmethod
    def _extract_steps_from_text(text):
        """
        Extract numbered steps from AI-generated text
        Args:
            text (str): AI-generated text
        Returns:
            list: Extracted steps
        """
        steps = []
        
        # Look for numbered lines (1. 2. 3. etc.)
        pattern = r'\d+\.\s*([^\n]+)'
        matches = re.findall(pattern, text)
        
        for match in matches:
            step = match.strip()
            # Filter out very short or weird steps
            if len(step) > 10 and len(step) < 100:
                # Capitalize first letter
                step = step[0].upper() + step[1:]
                # Remove trailing punctuation
                step = step.rstrip('.,;:')
                steps.append(step)
        
        return steps
    
    @classmethod
    def generate_subtasks(cls, task_title, task_description='', use_ai=True):
        """
        Main function to generate subtasks
        Tries AI first, falls back to templates
        
        Args:
            task_title (str): Task title
            task_description (str): Task description
            use_ai (bool): Whether to try AI generation
        
        Returns:
            dict: {
                'subtasks': list of subtask strings,
                'method': 'ai' or 'template',
                'task_type': detected task type
            }
        """
        # Try AI generation first
        if use_ai:
            ai_subtasks = cls.generate_with_ai(task_title, task_description)
            if ai_subtasks:
                return {
                    'subtasks': ai_subtasks,
                    'method': 'ai',
                    'task_type': 'ai_generated'
                }
        
        # Fallback to template-based generation
        task_type = cls.detect_task_type(task_title, task_description)
        template_steps = cls.TASK_TEMPLATES.get(task_type, cls.TASK_TEMPLATES['generic'])
        
        return {
            'subtasks': template_steps,
            'method': 'template',
            'task_type': task_type
        }


def generate_task_breakdown(task):
    """
    Convenience function to generate breakdown for a task object
    
    Args:
        task: Task model instance
    
    Returns:
        dict: Breakdown result with subtasks
    
    Example:
        >>> breakdown = generate_task_breakdown(my_task)
        >>> print(breakdown['subtasks'])
        ['Research requirements', 'Create plan', 'Execute', ...]
    """
    service = TaskBreakdownService()
    return service.generate_subtasks(
        task_title=task.title,
        task_description=task.description or '',
        use_ai=True
    )


# What this code does:

# Lazy-loads GPT-2 model (only when first needed, not on every request)
# Tries AI generation first using GPT-2
# Falls back to smart templates if AI fails
# Detects task type (report, meeting, code, bug, etc.)
# Returns clean, actionable subtasks



def warmup_ai_model():
    """
    Pre-load AI model on server startup (optional)
    Call this in apps.py ready() method for faster first-time use
    """
    try:
        TaskBreakdownService.get_generator()
        logger.info("✅ AI model warmed up successfully!")
    except Exception as e:
        logger.warning(f"AI model warmup failed: {e}")