from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, RegisterSerializer

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = RegisterSerializer

class ManageUserView(generics.RetrieveUpdateAPIView):
    """Manage the authenticated user"""
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
        return self.request.user

class DashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        
        # 1. Latest Mood
        # Avoid circular imports if possible, or do robust imports
        from wellness.models import MoodEntry
        from wellness.serializers import MoodEntrySerializer
        latest_mood = MoodEntry.objects.filter(user=user).first()
        mood_data = MoodEntrySerializer(latest_mood).data if latest_mood else None
        
        # 2. Active Program
        from programs.models import UserProgramEnrollment
        from programs.serializers import UserProgramEnrollmentSerializer
        active_enrollment = UserProgramEnrollment.objects.filter(user=user, is_completed=False).first()
        program_data = UserProgramEnrollmentSerializer(active_enrollment).data if active_enrollment else None

        # 3. Recent Conversations (Count)
        chat_count = user.conversations.count() # utilizing the related_name='conversations'
        
        return Response({
            "greeting": f"Salaam, {user.username or user.email}",
            "mood": mood_data,
            "active_program": program_data,
            "total_conversations": chat_count
        })
