from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

class MoodEntry(models.Model):
    class MoodLabel(models.TextChoices):
        HAPPY = 'happy', _('Happy')
        SAD = 'sad', _('Sad')
        ANXIOUS = 'anxious', _('Anxious')
        CALM = 'calm', _('Calm')
        STRESSED = 'stressed', _('Stressed')
        ANGRY = 'angry', _('Angry')
        NEUTRAL = 'neutral', _('Neutral')
        GRATEFUL = 'grateful', _('Grateful')

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mood_entries')
    score = models.IntegerField(help_text="Scale 1-10")
    label = models.CharField(max_length=20, choices=MoodLabel.choices)
    note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Optional: Tags or specific triggers could be added specifically here or as a separate model
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Mood Entries"

    def __str__(self):
        return f"{self.user} - {self.label} ({self.score}) on {self.created_at.date()}"
