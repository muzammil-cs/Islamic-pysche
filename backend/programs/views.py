from rest_framework import viewsets, permissions, status, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.shortcuts import get_object_or_404
from .models import Program, UserProgramEnrollment, UserProgramProgress, ProgramDay
from .serializers import (
    ProgramSerializer, ProgramDetailSerializer, 
    UserProgramEnrollmentSerializer, UserProgramProgressSerializer
)

class ProgramViewSet(viewsets.ReadOnlyModelViewSet):
    """
    List and retrieve available wellness programs.
    """
    queryset = Program.objects.filter(is_active=True)
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProgramDetailSerializer
        return ProgramSerializer

    @action(detail=True, methods=['post'])
    def enroll(self, request, pk=None):
        program = self.get_object()
        user = request.user
        
        if UserProgramEnrollment.objects.filter(user=user, program=program).exists():
            return Response({"detail": "Already enrolled in this program."}, status=status.HTTP_400_BAD_REQUEST)
        
        enrollment = UserProgramEnrollment.objects.create(user=user, program=program)
        return Response(UserProgramEnrollmentSerializer(enrollment).data, status=status.HTTP_201_CREATED)

class EnrollmentViewSet(viewsets.GenericViewSet, mixins.ListModelMixin, mixins.RetrieveModelMixin):
    """
    Manage user enrollments and progress.
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserProgramEnrollmentSerializer

    def get_queryset(self):
        return UserProgramEnrollment.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def complete_day(self, request, pk=None):
        enrollment = self.get_object()
        
        # Expecting 'day_number' in body
        day_number = request.data.get('day_number')
        if not day_number:
            return Response({"detail": "day_number is required."}, status=status.HTTP_400_BAD_REQUEST)
            
        program_day = get_object_or_404(ProgramDay, program=enrollment.program, day_number=day_number)
        
        # Update or create progress
        progress, created = UserProgramProgress.objects.get_or_create(
            enrollment=enrollment, 
            day=program_day
        )
        
        if not progress.completed:
            progress.completed = True
            progress.completed_at = timezone.now()
            progress.save()
            
            # Advance current day if strictly linear (optional logic)
            if enrollment.current_day == program_day.day_number and enrollment.current_day < enrollment.program.duration_days:
                enrollment.current_day += 1
                enrollment.save()
            
            # Check for program completion
            completed_days = UserProgramProgress.objects.filter(enrollment=enrollment, completed=True).count()
            if completed_days >= enrollment.program.duration_days:
                enrollment.is_completed = True
                enrollment.save()
                
        return Response({"detail": "Day completed successfully.", "current_day": enrollment.current_day})
