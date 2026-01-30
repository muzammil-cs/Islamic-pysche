from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer
from .services import ChatService
import logging

logger = logging.getLogger(__name__)

class ConversationViewSet(viewsets.ModelViewSet):
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user).order_by('-updated_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    def update(self, request, *args, **kwargs):
        """Update conversation (primarily for renaming)"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)
    
    def partial_update(self, request, *args, **kwargs):
        """Partial update for PATCH requests"""
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        """Delete conversation"""
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['post'])
    def add_message(self, request, pk=None):
        conversation = self.get_object()
        content = request.data.get('content')
        
        if not content:
            return Response({'error': 'Content is required'}, status=status.HTTP_400_BAD_REQUEST)

        # Delegate logic to ChatService
        try:
            service = ChatService()
            assistant_message = service.process_message(conversation, content)
            
            # Auto-generate title if this is the first user message
            if conversation.title == 'New Conversation' or not conversation.title:
                # Use first 50 chars of user message as title
                conversation.title = content[:50] + ('...' if len(content) > 50 else '')
                conversation.save()
            
            return Response(MessageSerializer(assistant_message).data)
        except Exception as e:
            logger.error(f"CRITICAL: Add Message Failed: {e}", exc_info=True)
            return Response(
                {'error': 'Service temporarily unavailable. Please try again.'}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

