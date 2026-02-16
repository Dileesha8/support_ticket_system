from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from django.db.models import Q, Count, Avg
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta
import logging

from .models import Ticket
from .serializers import (
    TicketSerializer,
    TicketCreateSerializer,
    TicketUpdateSerializer,
    ClassifyRequestSerializer,
    ClassifyResponseSerializer,
)
from .llm_service import llm_classifier

logger = logging.getLogger(__name__)


class TicketViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing support tickets.
    
    Supports:
    - List all tickets with filtering by category, priority, status
    - Search by title and description
    - Create new tickets
    - Update existing tickets (PATCH)
    - Retrieve individual tickets
    """
    
    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'create':
            return TicketCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return TicketUpdateSerializer
        return TicketSerializer
    
    def get_queryset(self):
        """
        Filter queryset based on query parameters.
        
        Supports:
        - ?category=billing
        - ?priority=high
        - ?status=open
        - ?search=login problem
        
        All filters can be combined.
        """
        queryset = Ticket.objects.all().order_by('-created_at')
        
        # Filter by category
        category = self.request.query_params.get('category', None)
        if category:
            queryset = queryset.filter(category=category)
        
        # Filter by priority
        priority = self.request.query_params.get('priority', None)
        if priority:
            queryset = queryset.filter(priority=priority)
        
        # Filter by status
        ticket_status = self.request.query_params.get('status', None)
        if ticket_status:
            queryset = queryset.filter(status=ticket_status)
        
        # Search in title and description
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )
        
        return queryset
    
    def create(self, request, *args, **kwargs):
        """Create a new ticket and return 201 status."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        # Return full ticket data with 201 status
        ticket = Ticket.objects.get(pk=serializer.instance.pk)
        response_serializer = TicketSerializer(ticket)
        
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=False, methods=['get'], url_path='stats')
    def stats(self, request):
        """
        Return aggregated statistics using database-level aggregation.
        
        Returns:
        - total_tickets: Total count of all tickets
        - open_tickets: Count of tickets with status='open'
        - avg_tickets_per_day: Average tickets created per day
        - priority_breakdown: Count by priority level
        - category_breakdown: Count by category
        
        Note: Uses Django ORM aggregate/annotate, NOT Python loops.
        """
        # Get all tickets
        all_tickets = Ticket.objects.all()
        
        # Total tickets count
        total_tickets = all_tickets.count()
        
        # Open tickets count (database-level filter + count)
        open_tickets = all_tickets.filter(status='open').count()
        
        # Average tickets per day (database-level aggregation)
        avg_tickets_per_day = 0.0
        if total_tickets > 0:
            # Get the date range
            first_ticket = all_tickets.order_by('created_at').first()
            last_ticket = all_tickets.order_by('-created_at').first()
            
            if first_ticket and last_ticket:
                # Calculate days between first and last ticket
                days_diff = (last_ticket.created_at - first_ticket.created_at).days
                
                # Ensure at least 1 day to avoid division by zero
                days_diff = max(days_diff, 1)
                
                # Calculate average
                avg_tickets_per_day = round(total_tickets / days_diff, 1)
        
        # Priority breakdown (database-level aggregation using Count)
        priority_breakdown = {}
        priority_counts = all_tickets.values('priority').annotate(
            count=Count('id')
        ).order_by('priority')
        
        # Initialize all priorities to 0
        for priority_choice in Ticket.PRIORITY_CHOICES:
            priority_breakdown[priority_choice[0]] = 0
        
        # Fill in actual counts
        for item in priority_counts:
            priority_breakdown[item['priority']] = item['count']
        
        # Category breakdown (database-level aggregation using Count)
        category_breakdown = {}
        category_counts = all_tickets.values('category').annotate(
            count=Count('id')
        ).order_by('category')
        
        # Initialize all categories to 0
        for category_choice in Ticket.CATEGORY_CHOICES:
            category_breakdown[category_choice[0]] = 0
        
        # Fill in actual counts
        for item in category_counts:
            category_breakdown[item['category']] = item['count']
        
        # Return stats
        return Response({
            'total_tickets': total_tickets,
            'open_tickets': open_tickets,
            'avg_tickets_per_day': avg_tickets_per_day,
            'priority_breakdown': priority_breakdown,
            'category_breakdown': category_breakdown,
        })


@api_view(['POST'])
def classify_ticket(request):
    """
    Classify a ticket description using LLM.
    
    Request body:
    {
        "description": "I can't login to my account"
    }
    
    Response:
    {
        "suggested_category": "account",
        "suggested_priority": "high"
    }
    
    Handles LLM failures gracefully by returning defaults.
    """
    # Validate request
    serializer = ClassifyRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
    
    description = serializer.validated_data['description']
    
    try:
        # Call LLM service
        classification = llm_classifier.classify_ticket(description)
        
        # Validate response
        response_serializer = ClassifyResponseSerializer(data=classification)
        if response_serializer.is_valid():
            return Response(classification, status=status.HTTP_200_OK)
        else:
            # Return defaults if validation fails
            logger.warning("LLM returned invalid classification, using defaults")
            return Response({
                'suggested_category': 'general',
                'suggested_priority': 'medium'
            }, status=status.HTTP_200_OK)
    
    except Exception as e:
        # Log error and return defaults
        logger.error(f"Error during classification: {e}")
        return Response({
            'suggested_category': 'general',
            'suggested_priority': 'medium'
        }, status=status.HTTP_200_OK)
