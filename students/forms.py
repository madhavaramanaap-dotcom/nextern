from django import forms
from .models import StudentProfile, Skill


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model  = StudentProfile
        fields = [
            'cgpa', 'branch', 'batch_year', 'roll_number',
            'bio', 'github_url', 'linkedin_url', 'profile_photo'
        ]

    def clean_cgpa(self):
        cgpa = self.cleaned_data.get('cgpa')
        if cgpa is not None:
            if cgpa < 0 or cgpa > 10:
                raise forms.ValidationError('CGPA must be between 0 and 10.')
        return cgpa

    def clean_batch_year(self):
        batch_year = self.cleaned_data.get('batch_year')
        if batch_year is not None:
            if batch_year < 2000 or batch_year > 2030:
                raise forms.ValidationError('Enter a valid batch year.')
        return batch_year


class SkillForm(forms.ModelForm):
    class Meta:
        model  = Skill
        fields = ['name', 'proficiency']