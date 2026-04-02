import spacy
import dateparser
from datetime import datetime, timedelta
import re

# Load spaCy English model
# This loads once when module is imported, not on every function call
try:
    nlp = spacy.load('en_core_web_sm')
except OSError:
    # If model not found, download it
    import os
    os.system('python -m spacy download en_core_web_sm')
    nlp = spacy.load('en_core_web_sm')


class NLPTaskParser:        # NLP parser for task creation
    """
    Natural Language Processing parser for task creation
    Extracts: title, due_date, priority from natural language input
    
    Example inputs:
    - "Submit report by Friday 5pm high priority"
    - "Call dentist tomorrow urgent"
    - "Buy groceries next week low"
    """
    
    # Priority keywords mapping
    PRIORITY_KEYWORDS = {
        'high': ['urgent', 'important', 'critical', 'asap', 'high', 'priority', 'emergency'],
        'medium': ['medium', 'normal', 'moderate'],
        'low': ['low', 'minor', 'later', 'sometime', 'eventually']
    }
    
    def __init__(self, text):
        """
        Initialize parser with input text
        Args:
            text (str): Natural language task description
        """
        self.original_text = text
        self.doc = nlp(text)
        self.parsed_data = {
            'title': '',
            'due_date': None,
            'priority': 'medium',  # Default priority
            'nlp_input': text
        }
    
    def parse(self):
        """
        Main parsing function - orchestrates all extraction methods
        Returns:
            dict: Parsed task data
        """
        self._extract_priority()    # Extract priority from keywords in text
        self._extract_due_date()    # Extract due date from natural language
        self._extract_title()       # Extract clean task title by removing priority/date keywords
        
        return self.parsed_data
    
    def _extract_priority(self):
        """
        Extract priority from keywords in text
        Searches for priority-related words and assigns priority level
        """
        text_lower = self.original_text.lower()
        
        # Check for high priority keywords
        for keyword in self.PRIORITY_KEYWORDS['high']:
            if keyword in text_lower:
                self.parsed_data['priority'] = 'high'
                return
        
        # Check for low priority keywords
        for keyword in self.PRIORITY_KEYWORDS['low']:
            if keyword in text_lower:
                self.parsed_data['priority'] = 'low'
                return
        
        # Check for medium priority keywords (or default)
        for keyword in self.PRIORITY_KEYWORDS['medium']:
            if keyword in text_lower:
                self.parsed_data['priority'] = 'medium'
                return
    
    def _extract_due_date(self):
        """
        Extract due date from natural language
        Uses dateparser to convert phrases like "tomorrow", "next friday", "in 2 days"
        """
        # Common date patterns
        date_patterns = [
            r'by\s+(.+?)(?:\s+|$)',           # "by Friday"
            r'on\s+(.+?)(?:\s+|$)',           # "on Monday"
            r'until\s+(.+?)(?:\s+|$)',        # "until next week"
            r'before\s+(.+?)(?:\s+|$)',       # "before 5pm"
            r'(?:tomorrow|today|tonight)',     # Direct words
            r'next\s+\w+',                     # "next week", "next monday"
            r'in\s+\d+\s+\w+',                # "in 2 days", "in 3 hours"
        ]
        
        text_lower = self.original_text.lower()
        
        # Try each pattern
        for pattern in date_patterns:
            match = re.search(pattern, text_lower)
            if match:
                date_str = match.group(0)
                
                # Use dateparser to convert to datetime
                parsed_date = dateparser.parse(
                    date_str,
                    settings={
                        'PREFER_DATES_FROM': 'future',  # Assume future dates
                        'RELATIVE_BASE': datetime.now()
                    }
                )
                
                if parsed_date:
                    self.parsed_data['due_date'] = parsed_date
                    return
    
    def _extract_title(self):
        """
        Extract clean task title by removing priority/date keywords
        Creates a clean title from the original text
        """
        title = self.original_text
        
        # Remove priority keywords
        for priority_list in self.PRIORITY_KEYWORDS.values():
            for keyword in priority_list:
                # Use word boundaries to avoid partial matches
                title = re.sub(r'\b' + keyword + r'\b', '', title, flags=re.IGNORECASE)
        
        # Remove date-related phrases
        date_phrases = [
            r'by\s+\w+\s*\d*\s*\w*',
            r'on\s+\w+\s*\d*',
            r'until\s+\w+\s*\d*',
            r'before\s+\w+\s*\d*',
            r'tomorrow',
            r'today',
            r'tonight',
            r'next\s+\w+',
            r'in\s+\d+\s+\w+',
            r'\d{1,2}:\d{2}\s*(am|pm)?',  # Time like "5pm", "3:30pm"
        ]
        
        for phrase in date_phrases:
            title = re.sub(phrase, '', title, flags=re.IGNORECASE)
        
        # Clean up extra spaces and punctuation
        title = re.sub(r'\s+', ' ', title).strip()
        title = title.strip('.,;:-')
        
        # If title is empty or too short, use original text
        if len(title) < 3:
            title = self.original_text
        
        self.parsed_data['title'] = title.capitalize()


def parse_task_from_nlp(text):
    """
    Convenience function to parse task from natural language
    
    Args:
        text (str): Natural language task description
    
    Returns:
        dict: Parsed task data with keys: title, due_date, priority, nlp_input
    
    Example:
        >>> parse_task_from_nlp("Submit report by Friday 5pm urgent")
        {
            'title': 'Submit report',
            'due_date': datetime(2026, 4, 5, 17, 0),
            'priority': 'high',
            'nlp_input': 'Submit report by Friday 5pm urgent'
        }
    """
    parser = NLPTaskParser(text)
    return parser.parse()



# What this code does:

# NLPTaskParser class: Main parser that processes natural language
# _extract_priority(): Finds keywords like "urgent", "important" → sets priority
# _extract_due_date(): Finds dates like "tomorrow", "by Friday" → converts to datetime
# _extract_title(): Removes date/priority keywords → creates clean title
# parse_task_from_nlp(): Easy-to-use function that returns parsed data