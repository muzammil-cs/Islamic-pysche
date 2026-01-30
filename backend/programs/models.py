from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

class Program(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    duration_days = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title

class ProgramDay(models.Model):
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name='days')
    day_number = models.PositiveIntegerField()
    title = models.CharField(max_length=200)
    content = models.TextField(help_text="Markdown or HTML content for the day's guidance")
    tasks = models.JSONField(default=list, help_text="List of tasks for the day e.g. ['Read Quran', 'Do 5 min breathing']")
    
    class Meta:
        ordering = ['day_number']
        unique_together = ('program', 'day_number')
        
    def __str__(self):
        return f"{self.program.title} - Day {self.day_number}: {self.title}"

class UserProgramEnrollment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='program_enrollments')
    program = models.ForeignKey(Program, on_delete=models.CASCADE)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    current_day = models.PositiveIntegerField(default=1)
    is_completed = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ('user', 'program')
        
    def __str__(self):
        return f"{self.user} enrolled in {self.program}"

class UserProgramProgress(models.Model):
    enrollment = models.ForeignKey(UserProgramEnrollment, on_delete=models.CASCADE, related_name='progress')
    day = models.ForeignKey(ProgramDay, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ('enrollment', 'day')

    def __str__(self):
        status = "Completed" if self.completed else "Pending"
        return f"{self.enrollment.user} - {self.day} [{status}]"
