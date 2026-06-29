from django import forms
from .models import Company, Job


class CompanyForm(forms.ModelForm):
    class Meta:
        model  = Company
        fields = [
            'name', 'description', 'website',
            'location', 'industry', 'logo'
        ]

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if len(name) < 2:
            raise forms.ValidationError('Company name is too short.')
        return name


class JobForm(forms.ModelForm):
    class Meta:
        model  = Job
        fields = [
            'title', 'job_type', 'description', 'skills_required',
            'location', 'salary', 'min_cgpa', 'eligible_branches',
            'deadline', 'status'
        ]
        widgets = {
            'deadline': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_min_cgpa(self):
        cgpa = self.cleaned_data.get('min_cgpa')
        if cgpa is not None:
            if cgpa < 0 or cgpa > 10:
                raise forms.ValidationError('CGPA must be between 0 and 10.')
        return cgpa