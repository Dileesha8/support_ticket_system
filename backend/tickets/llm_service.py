import json
import logging
from django.conf import settings
from anthropic import Anthropic, APIError, APITimeoutError, APIConnectionError

logger = logging.getLogger(__name__)


class LLMClassifier:
    """
    Service class for classifying support tickets using Anthropic's Claude API.
    
    This service analyzes ticket descriptions and suggests:
    - Category: billing, technical, account, or general
    - Priority: low, medium, high, or critical
    """
    
    # Classification prompt - designed for accurate categorization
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
{{"category": "one_of_the_four_categories", "priority": "one_of_the_four_priorities"}}

Examples:
- "I can't log into my account" → {{"category": "account", "priority": "high"}}
- "The website is completely down for all users" → {{"category": "technical", "priority": "critical"}}
- "How do I change my profile picture?" → {{"category": "general", "priority": "low"}}
- "I was charged twice for my subscription" → {{"category": "billing", "priority": "high"}}
"""
    
    def __init__(self):
        """Initialize the Anthropic client."""
        self.api_key = settings.ANTHROPIC_API_KEY
        self.client = None
        if self.api_key:
            try:
                self.client = Anthropic(api_key=self.api_key)
            except Exception as e:
                logger.error(f"Failed to initialize Anthropic client: {e}")
    
    def classify_ticket(self, description: str) -> dict:
        """
        Classify a ticket description into category and priority.
        
        Args:
            description: The ticket description text
            
        Returns:
            dict with 'suggested_category' and 'suggested_priority' keys,
            or None values if classification fails
        """
        # Return defaults if no API key configured
        if not self.client or not self.api_key:
            logger.warning("LLM API key not configured, returning default classification")
            return self._get_default_classification()
        
        try:
            # Call Claude API
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=200,
                temperature=0,  # Use 0 for deterministic classification
                messages=[
                    {
                        "role": "user",
                        "content": self.CLASSIFICATION_PROMPT.format(description=description)
                    }
                ]
            )
            
            # Extract response text
            response_text = message.content[0].text.strip()
            logger.info(f"LLM response: {response_text}")
            
            # Parse JSON response
            try:
                classification = json.loads(response_text)
                
                # Validate response format
                if 'category' in classification and 'priority' in classification:
                    category = classification['category']
                    priority = classification['priority']
                    
                    # Validate category and priority values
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
                    logger.error("LLM response missing required fields")
                    return self._get_default_classification()
                    
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM response as JSON: {e}")
                # Try to extract category and priority from text
                return self._extract_from_text(response_text)
        
        except APITimeoutError:
            logger.error("LLM API request timed out")
            return self._get_default_classification()
        
        except APIConnectionError:
            logger.error("Failed to connect to LLM API")
            return self._get_default_classification()
        
        except APIError as e:
            logger.error(f"LLM API error: {e}")
            return self._get_default_classification()
        
        except Exception as e:
            logger.error(f"Unexpected error during classification: {e}")
            return self._get_default_classification()
    
    def _extract_from_text(self, text: str) -> dict:
        """
        Fallback method to extract category and priority from non-JSON text.
        """
        text_lower = text.lower()
        
        # Try to find category
        category = 'general'
        for cat in ['billing', 'technical', 'account', 'general']:
            if cat in text_lower:
                category = cat
                break
        
        # Try to find priority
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
        """
        Return default classification when LLM is unavailable or fails.
        """
        return {
            'suggested_category': 'general',
            'suggested_priority': 'medium'
        }


# Global instance
llm_classifier = LLMClassifier()
