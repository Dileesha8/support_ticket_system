from rest_framework import serializers
from .models import Ticket


class TicketSerializer(serializers.ModelSerializer):
    """
    Serializer for Ticket model with all fields.
    """
    
    class Meta:
        model = Ticket
        fields = [
            'id',
            'title',
            'description',
            'category',
            'priority',
            'status',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_title(self, value):
        """Ensure title is not empty and within max length."""
        if not value or not value.strip():
            raise serializers.ValidationError("Title cannot be empty.")
        if len(value) > 200:
            raise serializers.ValidationError("Title cannot exceed 200 characters.")
        return value.strip()
    
    def validate_description(self, value):
        """Ensure description is not empty."""
        if not value or not value.strip():
            raise serializers.ValidationError("Description cannot be empty.")
        return value.strip()


class TicketCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating tickets with validation.
    """
    
    class Meta:
        model = Ticket
        fields = ['title', 'description', 'category', 'priority', 'status']
        extra_kwargs = {
            'status': {'default': 'open'},
        }


class TicketUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating tickets (partial updates allowed).
    """
    
    class Meta:
        model = Ticket
        fields = ['title', 'description', 'category', 'priority', 'status']
        extra_kwargs = {
            'title': {'required': False},
            'description': {'required': False},
            'category': {'required': False},
            'priority': {'required': False},
            'status': {'required': False},
        }


class ClassifyRequestSerializer(serializers.Serializer):
    """
    Serializer for LLM classification request.
    """
    description = serializers.CharField(required=True, allow_blank=False)
    
    def validate_description(self, value):
        """Ensure description is not empty."""
        if not value or not value.strip():
            raise serializers.ValidationError("Description cannot be empty.")
        return value.strip()


class ClassifyResponseSerializer(serializers.Serializer):
    """
    Serializer for LLM classification response.
    """
    suggested_category = serializers.ChoiceField(
        choices=['billing', 'technical', 'account', 'general']
    )
    suggested_priority = serializers.ChoiceField(
        choices=['low', 'medium', 'high', 'critical']
    )
