from rest_framework import serializers
from .models import Assessment, AssessmentResult

class AssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assessment
        fields = ['id', 'title', 'assessment_type', 'description', 'questions']

class AssessmentResultSerializer(serializers.ModelSerializer):
    assessment_title = serializers.CharField(source='assessment.title', read_only=True)
    
    class Meta:
        model = AssessmentResult
        fields = ['id', 'assessment', 'assessment_title', 'answers', 'total_score', 'interpretation', 'completed_at']
        read_only_fields = ['id', 'completed_at', 'user', 'total_score', 'interpretation']
