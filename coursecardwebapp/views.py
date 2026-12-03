"""Views for the CourseCard app: one function per page.
Each takes the browser's request and returns the page to show, or sends the browser to another page."""

from django.shortcuts import render, redirect, get_object_or_404
from .forms import CourseForm, SHORT_FORMS   # the course form, and the short day groups ('Mon - Fri', 'Mon - Sat')
from django.contrib.auth.forms import UserCreationForm   # built-in form: a username, two passwords, and their checks
from .models import Course
from django.contrib.auth.decorators import login_required, user_passes_test   # built-in page guards (@ lines)
from django.utils import timezone   # Django's timezone helper: the current time in the project's TIME_ZONE

# --- Pages: welcome, Today and Sign up ---
# A guard for pages meant only for visitors: anyone logged in fails the test and is sent to Today (no ?next= added)
logged_out_only = user_passes_test(lambda user: user.is_anonymous, 'today', redirect_field_name=None)

@logged_out_only   # logged-in students have no use for the welcome page
def home_page(request):
    return render(request, 'home.html')

@login_required   # only logged-in students can open this page; everyone else is sent to the Log in page
def today_page(request):
    now = timezone.localtime()    # current date and time in New York time (TIME_ZONE in settings.py)
    today = now.strftime('%a')    # 'Mon', 'Tue' ... 'Sun'. The app has no Sunday, so on Sunday no course matches
    # Build the list in one go: each of this student's courses (earliest first) that meets today.
    # SHORT_FORMS turns 'Mon - Fri' and 'Mon - Sat' into a list of days; 'Tue, Thu' stays as text; "in" works on both
    courses = [course for course in request.user.course_set.order_by('startTime')
               if today in SHORT_FORMS.get(course.meetingDays, course.meetingDays)]
    return render(request, 'today.html', {'now': now, 'courses': courses})

@logged_out_only   # logged-in students already have an account
def signup_page(request):
    # Empty when they first open the page (GET); filled with what they typed after pressing Sign up (POST)
    form = UserCreationForm(request.POST or None)
    if form.is_valid():   # is the username free? do the passwords match and look strong enough?
        form.save()   # creates the user in the database
        return redirect('login')   # after signing up, send the new student to the Log in page
    return render(request, 'signup.html', {'form': form})   # show the page, with error messages if something is wrong

# --- Stefanos's page: one page with the add box, the course list and the selected course ---
@login_required
def courses_page(request, course_id=None):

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
@login_required
def course_edit_page(request, course_id):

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
@login_required
def course_delete(request, course_id):

    # Only let the owner delete the course; anyone else gets a 404 error
    course = get_object_or_404(Course, id=course_id, user=request.user)

    if request.method == 'POST':
        course.delete()

    # Back to the course list either way
    return redirect('courses')


# --- Calendar: not built yet, so it shows a "Coming soon" page ---
def calendar_page(request):
    return render(request, 'calendar.html')