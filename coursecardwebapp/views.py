"""Views for the CourseCard app: one function per page.
Each takes the browser's request and returns the page to show, or sends the browser to another page."""

from django.shortcuts import render, redirect, get_object_or_404
from .forms import CourseForm   # the course form
from django.contrib.auth.forms import UserCreationForm   # built-in form: a username, two passwords, and their checks
from .models import Course, MeetingTime, OfficeHour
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

# Every day a course can meet on, in week order (a constant, so it stays in capitals)
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']


# Reads and checks the day and time boxes (meeting_times_fields.html).
# prefix picks the group of boxes: '' for meeting times, 'office_' for office hours.
# required=True means at least one day must be ticked; office hours can be left empty.
# Returns one row per day (to show the boxes again) and a list of error messages.
def readTimes(request, prefix, required):
    rows = []
    errors = []
    daysPicked = 0
    for day in DAYS:
        # A ticked checkbox sends 'on'
        checked = request.POST.get(prefix + 'day_' + day) == 'on'
        # Times come in like '09:05', or '' if left empty
        start = request.POST.get(prefix + 'start_' + day, '')
        end = request.POST.get(prefix + 'end_' + day, '')
        if checked:
            daysPicked = daysPicked + 1
            if start == '' or end == '':
                errors.append(day + ' needs a start time and an end time.')
            # 24-hour 'HH:MM' text sorts the same way as the times do
            elif end <= start:
                errors.append(day + ': the end time must be after the start time.')
        rows.append({'day': day, 'checked': checked, 'start': start, 'end': end})
    if required and daysPicked == 0:
        errors.append('Pick at least one meeting day.')
    return rows, errors


# Turns saved MeetingTime or OfficeHour rows into day rows, so the edit form starts filled in.
# With no times, every day starts empty (for the "Add Course" box).
def savedRows(times):
    rows = []
    for day in DAYS:
        row = {'day': day, 'checked': False, 'start': '', 'end': ''}
        for time in times:
            if time.day == day:
                row = {'day': day, 'checked': True,
                       'start': time.startTime.strftime('%H:%M'), 'end': time.endTime.strftime('%H:%M')}
        rows.append(row)
    return rows


def saveMeetingTimes(course, rows):
    for row in rows:
        if row['checked']:
            MeetingTime(course=course, day=row['day'], startTime=row['start'], endTime=row['end']).save()


def saveOfficeHours(course, rows):
    for row in rows:
        if row['checked']:
            OfficeHour(course=course, day=row['day'], startTime=row['start'], endTime=row['end']).save()


# The student's courses, newest first ('-id'), each with its meeting times for the list on the left
def getCourses(user):
    courses = Course.objects.filter(user=user).order_by('-id')
    for course in courses:
        course.times = MeetingTime.objects.filter(course=course).order_by('id')
    return courses


@login_required
def coursesPage(request, courseId=None):
    courses = getCourses(request.user)

    selected = None
    selectedTimes = None
    selectedOfficeHours = None

    # Only the owner can open a course; anyone else gets a 404
    if courseId is not None:
        selected = get_object_or_404(Course, id=courseId, user=request.user)
        selectedTimes = MeetingTime.objects.filter(course=selected).order_by('id')
        selectedOfficeHours = OfficeHour.objects.filter(course=selected).order_by('id')

    # "Add" was clicked: save only if the form, the meeting times and the office hours are all valid
    if request.method == 'POST':
        form = CourseForm(request.POST)
        rows, timeErrors = readTimes(request, '', True)
        officeRows, officeErrors = readTimes(request, 'office_', False)
        if form.is_valid() and len(timeErrors) == 0 and len(officeErrors) == 0:
            # commit=False builds the course without saving, so the owner can be set first
            course = form.save(commit=False)
            course.user = request.user
            course.save()
            # The course must be saved first, so its times can point to it
            saveMeetingTimes(course, rows)
            saveOfficeHours(course, officeRows)
            return redirect('course_details', courseId=course.id)
    else:
        form = CourseForm()
        rows = savedRows([])
        timeErrors = []
        officeRows = savedRows([])
        officeErrors = []

    return render(request, 'courses.html', {
        'form': form,
        'rows': rows,
        'timeErrors': timeErrors,
        'officeRows': officeRows,
        'officeErrors': officeErrors,
        'courses': courses,
        'selected': selected,
        'selectedTimes': selectedTimes,
        'selectedOfficeHours': selectedOfficeHours,
    })


# Same page, with the course from the address open on the right
def courseDetailsPage(request, courseId):
    return coursesPage(request, courseId)


# Same page, with this course's card turned into an edit form
@login_required
def courseEditPage(request, courseId):
    # Only the owner can edit the course; anyone else gets a 404
    course = get_object_or_404(Course, id=courseId, user=request.user)
    courses = getCourses(request.user)

    # instance=course changes this course instead of making a new one.
    # prefix='edit' gives the edit boxes their own ids, since the "Add Course" box has the same fields.
    if request.method == 'POST':
        editForm = CourseForm(request.POST, instance=course, prefix='edit')
        editRows, editTimeErrors = readTimes(request, '', True)
        editOfficeRows, editOfficeErrors = readTimes(request, 'office_', False)
        if editForm.is_valid() and len(editTimeErrors) == 0 and len(editOfficeErrors) == 0:
            editForm.save()
            # Replace the old days and times with the new ones
            MeetingTime.objects.filter(course=course).delete()
            saveMeetingTimes(course, editRows)
            OfficeHour.objects.filter(course=course).delete()
            saveOfficeHours(course, editOfficeRows)
            return redirect('course_details', courseId=course.id)
    else:
        editForm = CourseForm(instance=course, prefix='edit')
        editRows = savedRows(MeetingTime.objects.filter(course=course))
        editTimeErrors = []
        editOfficeRows = savedRows(OfficeHour.objects.filter(course=course))
        editOfficeErrors = []

    return render(request, 'courses.html', {
        # The "Add Course" box stays empty
        'form': CourseForm(),
        'rows': savedRows([]),
        'timeErrors': [],
        'officeRows': savedRows([]),
        'officeErrors': [],
        'editForm': editForm,
        'editRows': editRows,
        'editTimeErrors': editTimeErrors,
        'editOfficeRows': editOfficeRows,
        'editOfficeErrors': editOfficeErrors,
        'courses': courses,
        'selected': course,
        'selectedTimes': MeetingTime.objects.filter(course=course).order_by('id'),
        'selectedOfficeHours': OfficeHour.objects.filter(course=course).order_by('id'),
        'editing': course,
    })


# Deletes only on POST, so a plain link can't delete a course
@login_required
def courseDelete(request, courseId):
    # Only the owner can delete the course; anyone else gets a 404
    course = get_object_or_404(Course, id=courseId, user=request.user)
    if request.method == 'POST':
        # on_delete=CASCADE also deletes its meeting times and office hours
        course.delete()
    return redirect('courses')


# --- Calendar: not built yet, so it shows a "Coming soon" page ---
def calendar_page(request):
    return render(request, 'calendar.html')