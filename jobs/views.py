from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from .models import Company, Job, Application
from .forms import CompanyForm, JobForm


def student_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'student':
            messages.error(request, 'Access denied. Students only.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


def recruiter_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'recruiter':
            messages.error(request, 'Access denied. Recruiters only.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


@recruiter_required
def recruiter_dashboard(request):
    try:
        company = Company.objects.get(recruiter=request.user)
        jobs = Job.objects.filter(company=company)
        total_jobs        = jobs.count()
        active_jobs       = jobs.filter(status='active').count()
        total_applicants  = Application.objects.filter(
            job__company=company).count()
        shortlisted       = Application.objects.filter(
            job__company=company, status='shortlisted').count()
        context = {
            'company':          company,
            'jobs':             jobs,
            'total_jobs':       total_jobs,
            'active_jobs':      active_jobs,
            'total_applicants': total_applicants,
            'shortlisted':      shortlisted,
        }
    except Company.DoesNotExist:
        messages.warning(request, 'Please create your company profile first.')
        return redirect('company_profile')
    return render(request, 'jobs/recruiter_dashboard.html', context)


@recruiter_required
def company_profile(request):
    company = Company.objects.filter(recruiter=request.user).first()
    if request.method == 'POST':
        form = CompanyForm(request.POST, request.FILES, instance=company)
        if form.is_valid():
            company = form.save(commit=False)
            company.recruiter = request.user
            company.save()
            messages.success(request, 'Company profile saved successfully!')
            return redirect('recruiter_dashboard')
    else:
        form = CompanyForm(instance=company)
    return render(request, 'jobs/company_profile.html', {'form': form, 'company': company})


@recruiter_required
def create_job(request):
    try:
        company = Company.objects.get(recruiter=request.user)
    except Company.DoesNotExist:
        messages.warning(request, 'Please create your company profile first.')
        return redirect('company_profile')
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.company = company
            job.save()
            messages.success(request, f'Job "{job.title}" posted successfully!')
            return redirect('recruiter_jobs')
    else:
        form = JobForm()
    return render(request, 'jobs/job_form.html', {'form': form, 'action': 'Create'})


@recruiter_required
def edit_job(request, job_id):
    company = get_object_or_404(Company, recruiter=request.user)
    job     = get_object_or_404(Job, id=job_id, company=company)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, f'Job "{job.title}" updated successfully!')
            return redirect('recruiter_jobs')
    else:
        form = JobForm(instance=job)
    return render(request, 'jobs/job_form.html', {'form': form, 'action': 'Edit'})


@recruiter_required
def delete_job(request, job_id):
    company = get_object_or_404(Company, recruiter=request.user)
    job     = get_object_or_404(Job, id=job_id, company=company)
    if request.method == 'POST':
        job_title = job.title
        job.delete()
        messages.success(request, f'Job "{job_title}" deleted.')
        return redirect('recruiter_jobs')
    return render(request, 'jobs/delete_job.html', {'job': job})


@recruiter_required
def recruiter_jobs(request):
    company = get_object_or_404(Company, recruiter=request.user)
    jobs    = Job.objects.filter(company=company).order_by('-created_at')
    return render(request, 'jobs/recruiter_jobs.html', {'jobs': jobs})


@recruiter_required
def view_applicants(request, job_id):
    company      = get_object_or_404(Company, recruiter=request.user)
    job          = get_object_or_404(Job, id=job_id, company=company)
    applications = Application.objects.filter(
        job=job).select_related('student', 'student__student_profile')
    return render(request, 'jobs/applicants.html', {
        'job': job, 'applications': applications
    })


@recruiter_required
def update_application_status(request, application_id):
    company     = get_object_or_404(Company, recruiter=request.user)
    application = get_object_or_404(Application, id=application_id,
                                     job__company=company)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['shortlisted', 'rejected', 'offered']:
            application.status = new_status

            # handle offer letter upload
            if new_status == 'offered' and 'offer_letter' in request.FILES:
                application.offer_letter = request.FILES['offer_letter']

            application.save()
            messages.success(request,
                f'Application status updated to "{new_status}".')
    return redirect('view_applicants', job_id=application.job.id)


@student_required
def job_list(request):
    jobs = Job.objects.filter(
        status='active', deadline__gte=timezone.now().date()
    ).select_related('company').order_by('-created_at')

    # filter by job type
    job_type = request.GET.get('type')
    if job_type in ['internship', 'fulltime']:
        jobs = jobs.filter(job_type=job_type)

    # applied job ids for this student
    applied_job_ids = Application.objects.filter(
        student=request.user
    ).values_list('job_id', flat=True)

    return render(request, 'jobs/job_list.html', {
        'jobs':            jobs,
        'applied_job_ids': applied_job_ids,
        'selected_type':   job_type,
    })


@student_required
def job_detail(request, job_id):
    job     = get_object_or_404(Job, id=job_id, status='active')
    already_applied = Application.objects.filter(
        student=request.user, job=job).exists()
    return render(request, 'jobs/job_detail.html', {
        'job': job, 'already_applied': already_applied
    })


@student_required
def apply_job(request, job_id):
    job = get_object_or_404(Job, id=job_id, status='active')

    # check duplicate
    if Application.objects.filter(student=request.user, job=job).exists():
        messages.warning(request, 'You have already applied for this job.')
        return redirect('job_detail', job_id=job_id)

    if request.method == 'POST':
        cover_letter = request.POST.get('cover_letter', '')
        Application.objects.create(
            student=request.user,
            job=job,
            cover_letter=cover_letter,
            status='applied'
        )
        messages.success(request, f'Successfully applied for "{job.title}"!')
        return redirect('my_applications')

    return render(request, 'jobs/apply.html', {'job': job})