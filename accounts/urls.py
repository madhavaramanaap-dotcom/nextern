from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register/student/', views.register_student, name='register_student'),
    path('register/recruiter/', views.register_recruiter, name='register_recruiter'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_redirect, name='dashboard'),
    path('admin-panel/dashboard/', views.admin_dashboard, name='admin_dashboard'),
]