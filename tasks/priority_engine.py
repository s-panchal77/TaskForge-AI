import re
from datetime import datetime, timedelta

class PriorityEngine:
    """
    AI-powered priority suggestion engine
    Analyzes task title and context to suggest priority level
    Returns priority, confidence score, and reasoning
    """
    
    # High priority indicators
    HIGH_PRIORITY_KEYWORDS = [
        'urgent', 'asap', 'critical', 'emergency', 'important',
        'deadline', 'today', 'now', 'immediately', 'priority',
        'crucial', 'vital', 'essential', 'must', 'required'
    ]
    
    # Low priority indicators
    LOW_PRIORITY_KEYWORDS = [
        'later', 'sometime', 'eventually', 'maybe', 'consider',
        'think about', 'when possible', 'nice to have', 'optional',
        'low', 'minor', 'small'
    ]
    
    # Action words that indicate urgency
    URGENT_ACTIONS = [
        'fix', 'solve', 'resolve', 'complete', 'finish', 'submit',
        'deliver', 'send', 'call', 'contact', 'meet', 'respond'
    ]
    
    def __init__(self, task):
        """
        Initialize engine with a task object
        Args:
            task: Task model instance
        """
        self.task = task
        self.title_lower = task.title.lower() if task.title else ''
        self.description_lower = task.description.lower() if task.description else ''
        self.combined_text = f"{self.title_lower} {self.description_lower}"
    
    def suggest_priority(self):
        """
        Main function to suggest priority
        Returns:
            dict: {
                'priority': 'high'|'medium'|'low',
                'confidence': int (0-100),
                'reason': str (explanation)
            }
        """
        score = 50  # Start at medium (neutral)
        reasons = []
        
        # Factor 1: Keyword analysis (±30 points)
        keyword_score, keyword_reason = self._analyze_keywords()
        score += keyword_score
        if keyword_reason:
            reasons.append(keyword_reason)
        
        # Factor 2: Due date urgency (±20 points)
        due_date_score, due_date_reason = self._analyze_due_date()
        score += due_date_score
        if due_date_reason:
            reasons.append(due_date_reason)
        
        # Factor 3: Action word urgency (±10 points)
        action_score, action_reason = self._analyze_action_words()
        score += action_score
        if action_reason:
            reasons.append(action_reason)
        
        # Factor 4: Length and complexity (±5 points)
        complexity_score, complexity_reason = self._analyze_complexity()
        score += complexity_score
        if complexity_reason:
            reasons.append(complexity_reason)
        
        # Clamp score between 0-100
        score = max(0, min(100, score))
        
        # Determine priority based on score
        if score >= 70:
            priority = 'high'
        elif score >= 40:
            priority = 'medium'
        else:
            priority = 'low'
        
        # Calculate confidence (distance from thresholds)
        if priority == 'high':
            confidence = min(100, 50 + (score - 70))
        elif priority == 'low':
            confidence = min(100, 50 + (40 - score))
        else:
            confidence = max(60, 100 - abs(55 - score) * 2)
        
        # Build reason string
        reason = ' | '.join(reasons) if reasons else 'Based on general analysis'
        
        return {
            'priority': priority,
            'confidence': int(confidence),
            'reason': reason
        }
    
    def _analyze_keywords(self):
        """
        Analyze high/low priority keywords
        Returns:
            tuple: (score_delta, reason_string)
        """
        high_count = sum(1 for keyword in self.HIGH_PRIORITY_KEYWORDS 
                        if keyword in self.combined_text)
        low_count = sum(1 for keyword in self.LOW_PRIORITY_KEYWORDS 
                       if keyword in self.combined_text)
        
        if high_count > low_count:
            score = min(30, high_count * 15)
            reason = f"Contains {high_count} urgency keyword(s)"
            return (score, reason)
        elif low_count > high_count:
            score = min(-30, low_count * -15)
            reason = f"Contains {low_count} low-priority indicator(s)"
            return (score, reason)
        
        return (0, None)
    
    def _analyze_due_date(self):
        """
        Analyze due date urgency
        Returns:
            tuple: (score_delta, reason_string)
        """
        if not self.task.due_date:
            return (0, None)
        
        now = datetime.now()
        time_until_due = self.task.due_date.replace(tzinfo=None) - now
        
        if time_until_due.days < 0:
            return (20, "Overdue task")
        elif time_until_due.days == 0:
            return (20, "Due today")
        elif time_until_due.days == 1:
            return (15, "Due tomorrow")
        elif time_until_due.days <= 3:
            return (10, f"Due in {time_until_due.days} days")
        elif time_until_due.days <= 7:
            return (5, "Due this week")
        elif time_until_due.days > 30:
            return (-10, "Due date far in future")
        
        return (0, None)
    
    def _analyze_action_words(self):
        """
        Check for urgent action verbs
        Returns:
            tuple: (score_delta, reason_string)
        """
        # Get first word (usually the action verb)
        words = self.title_lower.split()
        if not words:
            return (0, None)
        
        first_word = words[0]
        if first_word in self.URGENT_ACTIONS:
            return (10, f"Action verb '{first_word}' suggests urgency")
        
        return (0, None)
    
    def _analyze_complexity(self):
        """
        Analyze task complexity based on length
        Returns:
            tuple: (score_delta, reason_string)
        """
        word_count = len(self.combined_text.split())
        
        if word_count > 30:
            return (5, "Complex task (detailed description)")
        elif word_count < 5:
            return (-5, "Simple task (short description)")
        
        return (0, None)


def suggest_priority_for_task(task):
    """
    Convenience function to get priority suggestion for a task
    
    Args:
        task: Task model instance
    
    Returns:
        dict: Priority suggestion with confidence and reason
    
    Example:
        >>> suggestion = suggest_priority_for_task(my_task)
        >>> print(suggestion)
        {
            'priority': 'high',
            'confidence': 85,
            'reason': 'Contains 2 urgency keyword(s) | Due tomorrow'
        }
    """
    engine = PriorityEngine(task)
    return engine.suggest_priority()



# What this code does:

# Analyzes task title and description for keywords
# Checks due date urgency
# Looks for action words (fix, submit, call, etc.)
# Calculates a score (0-100) and converts to priority
# Returns confidence level and human-readable reasoning