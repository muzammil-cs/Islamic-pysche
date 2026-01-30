from rest_framework import serializers
from .models import Program, ProgramDay, UserProgramEnrollment, UserProgramProgress

class ProgramDaySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgramDay
        fields = ['id', 'day_number', 'title', 'content', 'tasks']

class ProgramSerializer(serializers.ModelSerializer):
    class Meta:
        model = Program
        fields = ['id', 'title', 'description', 'duration_days', 'is_active', 'created_at']

class ProgramDetailSerializer(serializers.ModelSerializer):
    days = ProgramDaySerializer(many=True, read_only=True)
    
    class Meta:
        model = Program
        fields = ['id', 'title', 'description', 'duration_days', 'is_active', 'days']

class UserProgramEnrollmentSerializer(serializers.ModelSerializer):
    program_title = serializers.CharField(source='program.title', read_only=True)
    
    class Meta:
        model = UserProgramEnrollment
        fields = ['id', 'program', 'program_title', 'enrolled_at', 'current_day', 'is_completed']
        read_only_fields = ['enrolled_at', 'current_day', 'is_completed', 'user']

class UserProgramProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProgramProgress
        fields = ['id', 'enrollment', 'day', 'completed', 'completed_at']
        read_only_fields = ['enrollment', 'completed_at']
