from django import forms
from .models import Course


# The days and times (meeting times and office hours) are not part of this form.
# They are their own boxes on the page (meeting_times_fields.html) and are saved
# into the MeetingTime and OfficeHour tables by the views (see read_times in views.py).
class CourseForm(forms.ModelForm):

    class Meta:
        model = Course
        # user is left out on purpose: the view fills it in with whoever is logged in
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
