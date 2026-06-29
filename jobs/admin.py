from django.contrib import admin
from .models import Company, Job, Application


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display  = ('name', 'recruiter', 'industry', 'location', 'created_at')
    search_fields = ('name', 'recruiter__username')
    list_filter   = ('industry',)


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display  = ('title', 'company', 'job_type', 'location',
                     'deadline', 'status')
    list_filter   = ('job_type', 'status')
    search_fields = ('title', 'company__name')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display  = ('student', 'job', 'status', 'applied_at')
    list_filter   = ('status',)
    search_fields = ('student__username', 'job__title')