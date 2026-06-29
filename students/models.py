from django.db import models
from accounts.models import User


class StudentProfile(models.Model):
    BRANCH_CHOICES = [
        ('CSE', 'Computer Science'),
        ('ECE', 'Electronics'),
        ('MECH', 'Mechanical'),
        ('CIVIL', 'Civil'),
        ('IT', 'Information Technology'),
    ]

    user         = models.OneToOneField(User, on_delete=models.CASCADE,related_name='student_profile')
    cgpa         = models.DecimalField(max_digits=4, decimal_places=2,null=True, blank=True)
    branch       = models.CharField(max_length=10, choices=BRANCH_CHOICES, blank=True)
    batch_year   = models.IntegerField(null=True, blank=True)
    roll_number  = models.CharField(max_length=20, blank=True)
    bio          = models.TextField(blank=True)
    github_url   = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    resume       = models.FileField(upload_to='resumes/', blank=True, null=True)
    profile_photo= models.ImageField(upload_to='photos/', blank=True, null=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.branch}"

    def profile_complete(self):
        fields = [self.cgpa, self.branch, self.batch_year,self.roll_number, self.bio, self.github_url]
        filled = sum(1 for f in fields if f)
        return int((filled / len(fields)) * 100)


class Skill(models.Model):
    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('expert', 'Expert'),
    ]
    student     = models.ForeignKey(User, on_delete=models.CASCADE, related_name='skills')
    name        = models.CharField(max_length=50)
    proficiency = models.CharField(max_length=15, choices=LEVEL_CHOICES, default='beginner')

    def __str__(self):
        return f"{self.name} ({self.proficiency})"