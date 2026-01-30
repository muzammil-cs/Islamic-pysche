from django.db import models
from django.conf import settings

class Assessment(models.Model):
    class Type(models.TextChoices):
        GAD7 = 'GAD-7', 'General Anxiety Disorder-7'
        PHQ9 = 'PHQ-9', 'Patient Health Questionnaire-9'
        STRESS = 'STRESS', 'Perceived Stress Scale'
        CUSTOM = 'CUSTOM', 'Custom Assessment'

    title = models.CharField(max_length=200)
    assessment_type = models.CharField(max_length=20, choices=Type.choices)
    description = models.TextField()
    questions = models.JSONField(default=list)  # List of questions with options/scoring
    
    # Example format: 
    # [{"min": 0, "max": 5, "text": "Normal", "guidance": "Keep making dua..."}, ...]
    interpretation_rules = models.JSONField(default=list, blank=True)
    
    def __str__(self):
        return self.title

class AssessmentResult(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='assessment_results')
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE)
    answers = models.JSONField()  # Store user answers
    total_score = models.IntegerField()
    interpretation = models.TextField(blank=True)
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.assessment.title} - {self.user.username} - {self.total_score}"
