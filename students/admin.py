from django.contrib import admin
from .models import StudentProfile, Skill


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display  = ('user', 'branch', 'batch_year', 'cgpa', 'roll_number')
    list_filter   = ('branch', 'batch_year')
    search_fields = ('user__username', 'user__email', 'roll_number')


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display  = ('student', 'name', 'proficiency')
    list_filter   = ('proficiency',)
    search_fields = ('student__username', 'name')