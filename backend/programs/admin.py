from django.contrib import admin
from .models import Program, ProgramDay, UserProgramEnrollment

class ProgramDayInline(admin.StackedInline):
    model = ProgramDay
    extra = 1

@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ('title', 'duration_days', 'is_active')
    inlines = [ProgramDayInline]

@admin.register(UserProgramEnrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'program', 'current_day', 'is_completed')
    list_filter = ('is_completed', 'program')
