"""Views for the CourseCard app: one function per page.
Each takes the browser's request and returns the page to show, or sends the browser to another page."""

from django.shortcuts import render, redirect, get_object_or_404
from .forms import CourseForm   # the course form
from django.contrib.auth.forms import UserCreationForm   # built-in form: a username, two passwords, and their checks
from .models import Course, MeetingTime, OfficeHour
from django.contrib.auth.decorators import login_required, user_passes_test   # built-in page guards (@ lines)
from django.utils import timezone   # Django's timezone helper: the current time in the project's TIME_ZONE
from datetime import datetime   # used to check that a typed time is a real time, like 09:05

# --- Pages: welcome, Today and Sign up ---
# A guard for pages meant only for visitors: anyone logged in fails the test and is sent to Today (no ?next= added)
logged_out_only = user_passes_test(lambda user: user.is_anonymous, 'today', redirect_field_name=None)

@logged_out_only   # logged-in students have no use for the welcome page
def home_page(request):
    return render(request, 'home.html')

@login_required   # only logged-in students can open this page; everyone else is sent to the Log in page
def today_page(request):
    now = timezone.localtime()    # current date and time in New York time (TIME_ZONE in settings.py)
    today = now.strftime('%a')    # 'Mon', 'Tue' ... 'Sun'. The app has no Sunday, so on Sunday nothing matches
    # Today's meeting times for this student's courses, earliest first.
    # course__user means "the user of this meeting time's course"
    times = MeetingTime.objects.filter(course__user=request.user, day=today).order_by('startTime')
    return render(request, 'today.html', {'now': now, 'times': times})

@logged_out_only   # logged-in students already have an account
def signup_page(request):
    # Empty when they first open the page (GET); filled with what they typed after pressing Sign up (POST)
    form = UserCreationForm(request.POST or None)
    if form.is_valid():   # is the username free? do the passwords match and look strong enough?
        form.save()   # creates the user in the database
        return redirect('login')   # after signing up, send the new student to the Log in page
    return render(request, 'signup.html', {'form': form})   # show the page, with error messages if something is wrong

# --- Stefanos's page: one page with the add box, the course list and the selected course ---

# The days a course can meet on, in week order
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']


# Turns text like '09:05' into a time. Gives back None if the text is not a real time, such as 'abc' or '25:99'.
def to_time(text):
    try:
        return datetime.strptime(text, '%H:%M').time()
    except ValueError:
        return None


# Reads the day and time boxes the student filled in (meeting_times_fields.html).
# prefix tells which boxes: '' for the meeting times, 'office_' for the office hours.
# required=True means at least one day must be ticked (meeting times); office hours can be left empty.
# Gives back one row per day, for showing the boxes again, and a list of error messages.
def read_times(request, prefix, required):
    rows = []
    errors = []
    days_picked = 0
    for day in DAYS:
        checked = request.POST.get(prefix + 'day_' + day) == 'on'   # a ticked checkbox sends 'on'
        start = request.POST.get(prefix + 'start_' + day, '')       # like '09:05', or '' if left empty
        end = request.POST.get(prefix + 'end_' + day, '')
        if checked:
            days_picked = days_picked + 1
            if start == '' or end == '':
                errors.append(day + ' needs a start time and an end time.')
            elif to_time(start) is None or to_time(end) is None:   # not a real time, like 'abc'
                errors.append(day + ': the times must look like 09:05.')
            elif to_time(end) <= to_time(start):
                errors.append(day + ': the end time must be after the start time.')
        rows.append({'day': day, 'checked': checked, 'start': start, 'end': end})
    if required and days_picked == 0:
        errors.append('Pick at least one meeting day.')
    return rows, errors


# Makes the day rows from times that are already saved (MeetingTime or OfficeHour rows),
# so the edit form starts filled in. With no times, every day starts empty (for the "Add Course" box).
def saved_rows(times):
    rows = []
    for day in DAYS:
        row = {'day': day, 'checked': False, 'start': '', 'end': ''}
        for time in times:
            if time.day == day:
                row = {'day': day, 'checked': True,
                       'start': time.startTime.strftime('%H:%M'), 'end': time.endTime.strftime('%H:%M')}
        rows.append(row)
    return rows


# Saves one MeetingTime row for each ticked day
def save_meeting_times(course, rows):
    for row in rows:
        if row['checked']:
            MeetingTime(course=course, day=row['day'], startTime=row['start'], endTime=row['end']).save()


# Saves one OfficeHour row for each ticked day
def save_office_hours(course, rows):
    for row in rows:
        if row['checked']:
            OfficeHour(course=course, day=row['day'], startTime=row['start'], endTime=row['end']).save()


# Gets the student's courses (newest first) and gives each one its meeting times, for the list on the left
def get_courses(user):
    # each new course gets a higher id, so '-id' puts the newest at the top
    courses = Course.objects.filter(user=user).order_by('-id')
    for course in courses:
        course.times = MeetingTime.objects.filter(course=course).order_by('id')
    return courses


@login_required
def courses_page(request, course_id=None):

    # Only show the logged in student's courses
    courses = get_courses(request.user)

    # Starts with no course picked.
    selected = None
    selected_times = None
    selected_office_hours = None

    # If the course id is valid select it, otherwise show error 404
    if course_id is not None:
        selected = get_object_or_404(Course, id=course_id, user=request.user)
        selected_times = MeetingTime.objects.filter(course=selected).order_by('id')
        selected_office_hours = OfficeHour.objects.filter(course=selected).order_by('id')

    # When the user clicks "Add", validate and save the form, the meeting times and the office hours
    if request.method == 'POST':
        form = CourseForm(request.POST)
        rows, time_errors = read_times(request, '', True)
        office_rows, office_errors = read_times(request, 'office_', False)
        if form.is_valid() and len(time_errors) == 0 and len(office_errors) == 0:
            # Builds course from form
            course = form.save(commit=False)
            # Sets user as course owner
            course.user = request.user
            #Saves course to database
            course.save()
            # Saves the days and times (the course has to be saved first, so they can point to it)
            save_meeting_times(course, rows)
            save_office_hours(course, office_rows)
            # Open the new course on the right side
            return redirect('course_details', course_id=course.id)
    else:
        # Case for when the page opens without user clicking "Add"
        form = CourseForm()
        rows = saved_rows([])
        time_errors = []
        office_rows = saved_rows([])
        office_errors = []

    return render(request, 'courses.html', {
        'form': form,
        'rows': rows,
        'time_errors': time_errors,
        'office_rows': office_rows,
        'office_errors': office_errors,
        'courses': courses,
        'selected': selected,
        'selected_times': selected_times,
        'selected_office_hours': selected_office_hours,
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
    courses = get_courses(request.user)

    # prefix='edit' gives the edit boxes their own ids, so each label points to
    # the right box (the "Add Course" box on the same page has the same fields)

    # When the user clicks "Save", check the form and update the same course
    if request.method == 'POST':
        # instance=course means "change this course" instead of making a new one
        edit_form = CourseForm(request.POST, instance=course, prefix='edit')
        edit_rows, edit_time_errors = read_times(request, '', True)
        edit_office_rows, edit_office_errors = read_times(request, 'office_', False)
        if edit_form.is_valid() and len(edit_time_errors) == 0 and len(edit_office_errors) == 0:
            edit_form.save()
            # Remove the old days and times, then save the new ones
            MeetingTime.objects.filter(course=course).delete()
            save_meeting_times(course, edit_rows)
            OfficeHour.objects.filter(course=course).delete()
            save_office_hours(course, edit_office_rows)
            # Go back to the course on the right side
            return redirect('course_details', course_id=course.id)
    else:
        # Page just opened: fill the form with the course's current info
        edit_form = CourseForm(instance=course, prefix='edit')
        edit_rows = saved_rows(MeetingTime.objects.filter(course=course))
        edit_time_errors = []
        edit_office_rows = saved_rows(OfficeHour.objects.filter(course=course))
        edit_office_errors = []

    return render(request, 'courses.html', {
        # The "Add Course" box at the top stays empty for adding a new course
        'form': CourseForm(),
        'rows': saved_rows([]),
        'time_errors': [],
        'office_rows': saved_rows([]),
        'office_errors': [],
        'edit_form': edit_form,
        'edit_rows': edit_rows,
        'edit_time_errors': edit_time_errors,
        'edit_office_rows': edit_office_rows,
        'edit_office_errors': edit_office_errors,
        'courses': courses,
        'selected': course,
        'selected_times': MeetingTime.objects.filter(course=course).order_by('id'),
        'selected_office_hours': OfficeHour.objects.filter(course=course).order_by('id'),
        'editing': course,
    })


# Deletes a course when the user clicks "Delete" (only on POST, so a plain link can't delete)
@login_required
def course_delete(request, course_id):

    # Only let the owner delete the course; anyone else gets a 404 error
    course = get_object_or_404(Course, id=course_id, user=request.user)

    if request.method == 'POST':
        course.delete()   # on_delete=CASCADE also deletes its meeting times and office hours

    # Back to the course list either way
    return redirect('courses')


# --- Calendar: not built yet, so it shows a "Coming soon" page ---
def calendar_page(request):
    return render(request, 'calendar.html')