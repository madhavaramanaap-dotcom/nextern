from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import StudentRegistrationForm, RecruiterRegistrationForm
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import StudentRegistrationForm, RecruiterRegistrationForm
from django.contrib.auth import login, logout, authenticate

def home_view(request):
    return render(request, 'home.html')


def register_student(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to Nextern, {user.first_name}!')
            return redirect('student_dashboard')
    else:
        form = StudentRegistrationForm()
    return render(request, 'accounts/register_student.html', {'form': form})


def register_recruiter(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RecruiterRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to Nextern, {user.first_name}!')
            return redirect('recruiter_dashboard')
    else:
        form = RecruiterRegistrationForm()
    return render(request, 'accounts/register_recruiter.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')


@login_required
def dashboard_redirect(request):
    if request.user.role == 'student':
        return redirect('student_dashboard')
    elif request.user.role == 'recruiter':
        return redirect('recruiter_dashboard')
    elif request.user.role == 'admin':
        return redirect('admin_dashboard')
    return redirect('home')

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'admin':
            messages.error(request, 'Access denied. Admins only.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


@admin_required
def admin_dashboard(request):
    from jobs.models import Company, Job, Application
    from students.models import StudentProfile
    from .models import User

    # User counts
    total_students   = User.objects.filter(role='student').count()
    total_recruiters = User.objects.filter(role='recruiter').count()
    total_companies  = Company.objects.count()
    total_jobs       = Job.objects.count()
    active_jobs      = Job.objects.filter(status='active').count()

    # Application counts
    total_applications = Application.objects.count()
    shortlisted        = Application.objects.filter(status='shortlisted').count()
    rejected           = Application.objects.filter(status='rejected').count()
    offered            = Application.objects.filter(status='offered').count()

    # Placement stats
    placed_students = Application.objects.filter(
        status='offered'
    ).values('student').distinct().count()

    placement_percentage = 0
    if total_students > 0:
        placement_percentage = round((placed_students / total_students) * 100, 2)

    # Recent activity
    recent_applications = Application.objects.select_related(
        'student', 'job', 'job__company'
    ).order_by('-applied_at')[:10]

    recent_jobs = Job.objects.select_related(
        'company'
    ).order_by('-created_at')[:5]

    recent_students = User.objects.filter(
        role='student'
    ).order_by('-date_joined')[:5]

    context = {
        # counts
        'total_students':        total_students,
        'total_recruiters':      total_recruiters,
        'total_companies':       total_companies,
        'total_jobs':            total_jobs,
        'active_jobs':           active_jobs,

        # application stats
        'total_applications':    total_applications,
        'shortlisted':           shortlisted,
        'rejected':              rejected,
        'offered':               offered,

        # placement
        'placed_students':       placed_students,
        'placement_percentage':  placement_percentage,

        # recent activity
        'recent_applications':   recent_applications,
        'recent_jobs':           recent_jobs,
        'recent_students':       recent_students,
    }
    return render(request, 'accounts/admin_dashboard.html', context)