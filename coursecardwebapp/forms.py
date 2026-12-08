from django import forms
from .models import Course


# Days/times not in this form: see readTimes in views.py
class CourseForm(forms.ModelForm):

    class Meta:
        model = Course
        # No user field: the view sets the logged-in user
        fields = [
            'professorName', 'name',
            'building', 'room',
            'code', 'officeLocation',
        ]
        labels = {
            'code': 'Course Code',
            'name': 'Course Name',
            'professorName': 'Professor',
            'officeLocation': 'Office Location',
        }
