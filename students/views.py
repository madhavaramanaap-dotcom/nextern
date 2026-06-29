from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import StudentProfile, Skill
from .forms import StudentProfileForm, SkillForm
from jobs.models import Application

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


@student_required
def student_dashboard(request):
    profile    = StudentProfile.objects.filter(user=request.user).first()
    skills     = Skill.objects.filter(student=request.user)
    from jobs.models import Application
    applications = Application.objects.filter(student=request.user)
    total        = applications.count()
    shortlisted  = applications.filter(status='shortlisted').count()
    rejected     = applications.filter(status='rejected').count()
    offered      = applications.filter(status='offered').count()
    context = {
        'profile':     profile,
        'skills':      skills,
        'applications':applications,
        'total':       total,
        'shortlisted': shortlisted,
        'rejected':    rejected,
        'offered':     offered,
    }
    return render(request, 'students/dashboard.html', context)


@student_required
def student_profile(request):
    profile, created = StudentProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('student_profile')
    else:
        form = StudentProfileForm(instance=profile)
    return render(request, 'students/profile.html', {'form': form, 'profile': profile})


@student_required
def upload_resume(request):
    profile, created = StudentProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        if 'resume' in request.FILES:
            file = request.FILES['resume']
            if not file.name.endswith('.pdf'):
                messages.error(request, 'Only PDF files are allowed.')
                return redirect('upload_resume')
            if file.size > 5 * 1024 * 1024:
                messages.error(request, 'File size must be under 5MB.')
                return redirect('upload_resume')
            profile.resume = file
            profile.save()
            messages.success(request, 'Resume uploaded successfully!')
            return redirect('student_profile')
        else:
            messages.error(request, 'Please select a file.')
    return render(request, 'students/resume.html', {'profile': profile})


@student_required
def manage_skills(request):
    skills = Skill.objects.filter(student=request.user)
    if request.method == 'POST':
        form = SkillForm(request.POST)
        if form.is_valid():
            skill = form.save(commit=False)
            skill.student = request.user
            skill.save()
            messages.success(request, f'Skill "{skill.name}" added!')
            return redirect('manage_skills')
    else:
        form = SkillForm()
    return render(request, 'students/skills.html', {'skills': skills, 'form': form})


@student_required
def delete_skill(request, skill_id):
    skill = get_object_or_404(Skill, id=skill_id, student=request.user)
    if request.method == 'POST':
        skill_name = skill.name
        skill.delete()
        messages.success(request, f'Skill "{skill_name}" removed.')
    return redirect('manage_skills')


@student_required
def my_applications(request):
    applications = Application.objects.filter(
        student=request.user
    ).select_related('job', 'job__company').order_by('-applied_at')
    return render(request, 'students/applications.html',
                  {'applications': applications})

@student_required
def ai_interview_questions(request):
    questions = None
    error     = None

    if request.method == 'POST':
        role       = request.POST.get('role', '').strip()
        tech_stack = request.POST.get('tech_stack', '').strip()
        level      = request.POST.get('level', 'Fresher')

        if not role or not tech_stack:
            messages.error(request, 'Please fill in all fields.')
        else:
            try:
                import google.generativeai as genai
                from django.conf import settings

                genai.configure(api_key=settings.GEMINI_API_KEY)

                prompt = f"""
You are an expert technical interviewer.
Generate interview questions for a {level} {role} position.
Tech stack required: {tech_stack}

Provide exactly:
- 5 Technical Questions (with brief expected answer hints)
- 3 Behavioral Questions
- 2 HR Questions

Format your response exactly like this:

TECHNICAL QUESTIONS:
1. [question] | Hint: [hint]
2. [question] | Hint: [hint]
3. [question] | Hint: [hint]
4. [question] | Hint: [hint]
5. [question] | Hint: [hint]

BEHAVIORAL QUESTIONS:
1. [question]
2. [question]
3. [question]

HR QUESTIONS:
1. [question]
2. [question]
"""
                model    = genai.GenerativeModel('gemini-1.5-flash')
                response = model.generate_content(prompt)
                questions = response.text
                messages.success(request, 'Questions generated successfully!')

            except Exception as e:
                error = 'AI service unavailable. Please check your API key.'

    return render(request, 'students/ai_questions.html', {
        'questions': questions,
        'error':     error,
    })