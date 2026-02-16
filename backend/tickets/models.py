from django.db import models
from django.core.validators import MaxLengthValidator


class Ticket(models.Model):
    """
    Support ticket model with auto-suggested category and priority from LLM.
    """
    
    # Category choices
    CATEGORY_CHOICES = [
        ('billing', 'Billing'),
        ('technical', 'Technical'),
        ('account', 'Account'),
        ('general', 'General'),
    ]
    
    # Priority choices
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    # Status choices
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    title = models.CharField(
        max_length=200,
        blank=False,
        null=False,
        db_index=True,
        help_text="Brief title of the support ticket"
    )
    
    description = models.TextField(
        blank=False,
        null=False,
        help_text="Full description of the problem"
    )
    
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        blank=False,
        null=False,
        db_index=True,
        help_text="Ticket category (auto-suggested by LLM)"
    )
    
    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        blank=False,
        null=False,
        db_index=True,
        help_text="Ticket priority (auto-suggested by LLM)"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='open',
        blank=False,
        null=False,
        db_index=True,
        help_text="Current status of the ticket"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        help_text="Timestamp when ticket was created"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when ticket was last updated"
    )
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['category', 'priority']),
            models.Index(fields=['status']),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(category__in=['billing', 'technical', 'account', 'general']),
                name='valid_category'
            ),
            models.CheckConstraint(
                check=models.Q(priority__in=['low', 'medium', 'high', 'critical']),
                name='valid_priority'
            ),
            models.CheckConstraint(
                check=models.Q(status__in=['open', 'in_progress', 'resolved', 'closed']),
                name='valid_status'
            ),
        ]
    
    def __str__(self):
        return f"Ticket #{self.id}: {self.title}"
