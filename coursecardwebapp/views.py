"""Views for the CourseCard app: one function per page.

Each view receives the browser's request and returns the page to show,
or sends the browser on to another page.
"""

from django.shortcuts import render, redirect, get_object_or_404
# Bring in the form and the two day lists that are defined in forms.py
from .forms import CourseForm, ALL_DAYS, SHORT_FORMS
from django.contrib.auth.forms import UserCreationForm
# built into Django: makes a username box and two password boxes, and checks them
from .models import Course
from django.contrib.auth.decorators import login_required
# Django's timezone helper: gives the current time in the project's TIME_ZONE
from django.utils import timezone

# Create your views here.
def home(request):
    return render(request, 'home.html')

# --- Harith's pages ---
@login_required   # only logged in students can open this page; everyone else is sent to the log in page
def today_page(request):
    now = timezone.localtime()     # current date and time in New York time (TIME_ZONE in settings.py)
    day_number = now.weekday()     # Python counts Monday = 0 ... Sunday = 6

    # The app only has Mon to Sat, so Sunday (6) means no classes
    if day_number == 6:
        today_name = None
    else:
        today_name = ALL_DAYS[day_number]    # 0 gives 'Mon', 1 gives 'Tue', 2 gives 'Wed' ...

    todays_classes = []
    # Only this student's courses, earliest class first
    for course in Course.objects.filter(user=request.user).order_by('startTime'):
        if course.meetingDays in SHORT_FORMS:    # saved as 'Mon - Fri' or 'Mon - Sat'
            days = SHORT_FORMS[course.meetingDays]
        else:                                    # saved like 'Tue, Thu': cut at commas, trim the spaces
            days = [d.strip() for d in course.meetingDays.split(',')]
        if today_name in days:                   # is today one of this course's days?
            todays_classes.append(course)

    return render(request, 'today.html', {'now': now, 'classes': todays_classes})

def signup_page(request):
    form = UserCreationForm()                 # an empty form, ready to show
    if request.method == 'POST':              # POST = they pressed the Sign up button (GET = they just opened the page)
        form = UserCreationForm(request.POST) # fill the form with what they typed
        if form.is_valid():                   # is the username free? do the passwords match and look strong enough?
            form.save()                       # creates the user in the database
            return redirect('login')          # after signing up, send the new student to the log in page
    return render(request, 'signup.html', {'form': form})  # show the page, with error messages if something was wrong

# --- Stefanos's page: one page with the add box, the course list and the selected course ---
def courses_page(request, course_id=None):

    # If the user is not logged in, show the "please log in" message
    if not request.user.is_authenticated:
        return render(request, 'courses.html', {'needs_login': True})

    # Only show the logged in student's courses, most recently added first
    # (each new course gets a higher id, so '-id' puts the newest at the top)
    courses = Course.objects.filter(user=request.user).order_by('-id')

    # Starts with no course picked.
    selected = None

    # If the course id is valid select it, otherwise show error 404
    if course_id is not None:
        selected = get_object_or_404(Course, id=course_id, user=request.user)

    # When the user clicks "Add course", validate and save the form
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            # Builds course from form
            course = form.save(commit=False)
            # Sets user as course owner
            course.user = request.user
            #Saves course to database
            course.save()
            # Open the new course on the right side
            return redirect('course_details', course_id=course.id)
    else:
        # Case for when the page opens without user clicking "Add course"
        form = CourseForm()

    return render(request, 'courses.html', {
        'form': form,
        'courses': courses,
        'selected': selected,
    })


# Same page, but with one course picked (the number in the address) on the right side
def course_details_page(request, course_id):
    return courses_page(request, course_id)


# Same page, but this course's card opens up into a form so it can be changed
def course_edit_page(request, course_id):

    # If the user is not logged in, show the "please log in" message
    if not request.user.is_authenticated:
        return render(request, 'courses.html', {'needs_login': True})

    # Only let the owner edit the course; anyone else gets a 404 error
    course = get_object_or_404(Course, id=course_id, user=request.user)
    # Most recently added first, same as the main page
    courses = Course.objects.filter(user=request.user).order_by('-id')

    # prefix='edit' gives the edit boxes their own names, so they don't clash
    # with the "Add Course" box that is on the same page

    # When the user clicks "Save", check the form and update the same course
    if request.method == 'POST':
        # instance=course means "change this course" instead of making a new one
        edit_form = CourseForm(request.POST, instance=course, prefix='edit')
        if edit_form.is_valid():
            edit_form.save()
            # Go back to the course on the right side
            return redirect('course_details', course_id=course.id)
    else:
        # Page just opened: fill the form with the course's current info
        edit_form = CourseForm(instance=course, prefix='edit')

    return render(request, 'courses.html', {
        # The "Add Course" box at the top stays empty for adding a new course
        'form': CourseForm(),
        'edit_form': edit_form,
        'courses': courses,
        'selected': course,
        'editing': course,
    })


# Deletes a course when the user clicks "Delete" (only on POST, so a plain link can't delete)
def course_delete(request, course_id):

    # If the user is not logged in, show the "please log in" message
    if not request.user.is_authenticated:
        return render(request, 'courses.html', {'needs_login': True})

    # Only let the owner delete the course; anyone else gets a 404 error
    course = get_object_or_404(Course, id=course_id, user=request.user)

    if request.method == 'POST':
        course.delete()

    # Back to the course list either way
    return redirect('courses')


# --- Not assigned yet ---
def calendar_page(request):
    return render(request, 'calendar.html')