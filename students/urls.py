from django.urls import path
from . import views

urlpatterns = [
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/profile/', views.student_profile, name='student_profile'),
    path('student/resume/', views.upload_resume, name='upload_resume'),
    path('student/skills/', views.manage_skills, name='manage_skills'),
    path('student/skills/delete/<int:skill_id>/', views.delete_skill, name='delete_skill'),
    path('student/applications/', views.my_applications, name='my_applications'),
    path('student/ai-questions/', views.ai_interview_questions, name='ai_questions'),
]