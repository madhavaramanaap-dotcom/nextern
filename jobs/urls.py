from django.urls import path
from . import views

urlpatterns = [
    # Recruiter URLs
    path('recruiter/dashboard/', views.recruiter_dashboard, name='recruiter_dashboard'),
    path('recruiter/company/', views.company_profile, name='company_profile'),
    path('recruiter/jobs/', views.recruiter_jobs, name='recruiter_jobs'),
    path('recruiter/jobs/create/', views.create_job, name='create_job'),
    path('recruiter/jobs/<int:job_id>/edit/', views.edit_job, name='edit_job'),
    path('recruiter/jobs/<int:job_id>/delete/', views.delete_job, name='delete_job'),
    path('recruiter/jobs/<int:job_id>/applicants/', views.view_applicants, name='view_applicants'),
    path('recruiter/applications/<int:application_id>/update/', views.update_application_status, name='update_application_status'),

    # Student URLs
    path('jobs/', views.job_list, name='job_list'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
    path('jobs/<int:job_id>/apply/', views.apply_job, name='apply_job'),
]