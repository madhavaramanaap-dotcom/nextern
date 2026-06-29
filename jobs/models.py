from django.db import models
from accounts.models import User


class Company(models.Model):
    recruiter   = models.OneToOneField(User, on_delete=models.CASCADE,related_name='company')
    name        = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    website     = models.URLField(blank=True)
    location    = models.CharField(max_length=100, blank=True)
    industry    = models.CharField(max_length=100, blank=True)
    logo        = models.ImageField(upload_to='logos/', blank=True, null=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Companies'


class Job(models.Model):
    TYPE_CHOICES = [
        ('internship', 'Internship'),
        ('fulltime', 'Full Time'),
    ]
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('closed', 'Closed'),
    ]

    company          = models.ForeignKey(Company, on_delete=models.CASCADE,related_name='jobs')
    title            = models.CharField(max_length=200)
    job_type         = models.CharField(max_length=20, choices=TYPE_CHOICES)
    description      = models.TextField()
    skills_required  = models.TextField(help_text='Comma-separated skills')
    location         = models.CharField(max_length=100)
    salary           = models.CharField(max_length=50, blank=True)
    min_cgpa         = models.DecimalField(max_digits=3, decimal_places=2,default=0.00)
    eligible_branches= models.CharField(max_length=200, default='All')
    deadline         = models.DateField()
    status           = models.CharField(max_length=10, choices=STATUS_CHOICES,default='active')
    created_at       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} at {self.company.name}"

    def skills_list(self):
        return [s.strip() for s in self.skills_required.split(',')]


class Application(models.Model):
    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
        ('offered', 'Offer Received'),
    ]

    student      = models.ForeignKey(User, on_delete=models.CASCADE,related_name='applications')
    job          = models.ForeignKey(Job, on_delete=models.CASCADE,related_name='applications')
    status       = models.CharField(max_length=15, choices=STATUS_CHOICES,default='applied')
    cover_letter = models.TextField(blank=True)
    offer_letter = models.FileField(upload_to='offers/', blank=True, null=True)
    applied_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student', 'job')

    def __str__(self):
        return f"{self.student.get_full_name()} → {self.job.title}"