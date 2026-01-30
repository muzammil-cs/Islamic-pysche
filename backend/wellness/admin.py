from django.contrib import admin
from .models import MoodEntry

@admin.register(MoodEntry)
class MoodEntryAdmin(admin.ModelAdmin):
    list_display = ('user', 'score', 'label', 'created_at')
    list_filter = ('label', 'created_at')
    search_fields = ('user__email', 'note')
