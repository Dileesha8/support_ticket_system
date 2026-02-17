import json
import logging
from django.conf import settings
from openai import OpenAI

logger = logging.getLogger(__name__)


class LLMClassifier:
    """
    Service class for classifying support tickets using OpenAI's GPT.
    """
    
    CLASSIFICATION_PROMPT = """You are a support ticket classification assistant. Analyze the following support ticket description and classify it into a category and priority level.

Categories:
- billing: Issues related to payments, invoices, charges, refunds, subscription costs
- technical: Technical problems, bugs, errors, system issues, integration problems
- account: Account access, login issues, password resets, profile management, permissions
- general: General questions, feedback, feature requests, other inquiries

Priority Levels:
- critical: System is completely down, major security issue, complete loss of service, urgent financial impact
- high: Important functionality broken, significant business impact, time-sensitive issue
- medium: Moderate issue affecting some features, workaround available, standard request
- low: Minor issue, cosmetic problem, general inquiry, feature request

Ticket Description:
{description}

Respond with ONLY a JSON object in this exact format (no other text):
{{"category": "one_of_the_four_categories", "priority": "one_of_the_four_priorities"}}"""
    
    def __init__(self):
        """Initialize the OpenAI client."""
        self.api_key = settings.OPENAI_API_KEY
        self.client = None
        if self.api_key:
            try:
                self.client = OpenAI(api_key=self.api_key)
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
    
    def classify_ticket(self, description: str) -> dict:
        """
        Classify a ticket description into category and priority.
        """
        # Return defaults if no API key configured
        if not self.client or not self.api_key:
            logger.warning("OpenAI API key not configured, returning default classification")
            return self._get_default_classification()
        
        try:
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a support ticket classifier. Respond only with JSON."
                    },
                    {
                        "role": "user",
                        "content": self.CLASSIFICATION_PROMPT.format(description=description)
                    }
                ],
                temperature=0,
                max_tokens=100
            )
            
            # Extract response text
            response_text = response.choices[0].message.content.strip()
            logger.info(f"OpenAI response: {response_text}")
            
            # Parse JSON response
            try:
                classification = json.loads(response_text)
                
                # Validate response format
                if 'category' in classification and 'priority' in classification:
                    category = classification['category']
                    priority = classification['priority']
                    
                    # Validate values
                    valid_categories = ['billing', 'technical', 'account', 'general']
                    valid_priorities = ['low', 'medium', 'high', 'critical']
                    
                    if category not in valid_categories:
                        logger.warning(f"Invalid category '{category}', using default")
                        category = 'general'
                    
                    if priority not in valid_priorities:
                        logger.warning(f"Invalid priority '{priority}', using default")
                        priority = 'medium'
                    
                    return {
                        'suggested_category': category,
                        'suggested_priority': priority
                    }
                else:
                    logger.error("OpenAI response missing required fields")
                    return self._get_default_classification()
                    
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse OpenAI response as JSON: {e}")
                return self._extract_from_text(response_text)
        
        except Exception as e:
            logger.error(f"Error during classification: {e}")
            return self._get_default_classification()
    
    def _extract_from_text(self, text: str) -> dict:
        """Fallback method to extract category and priority from non-JSON text."""
        text_lower = text.lower()
        
        category = 'general'
        for cat in ['billing', 'technical', 'account', 'general']:
            if cat in text_lower:
                category = cat
                break
        
        priority = 'medium'
        for prio in ['critical', 'high', 'medium', 'low']:
            if prio in text_lower:
                priority = prio
                break
        
        return {
            'suggested_category': category,
            'suggested_priority': priority
        }
    
    def _get_default_classification(self) -> dict:
        """Return default classification when AI is unavailable."""
        return {
            'suggested_category': 'general',
            'suggested_priority': 'medium'
        }


# Global instance
llm_classifier = LLMClassifier()