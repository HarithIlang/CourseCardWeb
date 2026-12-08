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




# --- Stefanos: Courses page (add box, course list, course details) ---

# days list, constant (Mon - Sat)
DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']


# turns text like '09:05' into a time, None if it is not a real time like 'abc'
def toTime(text):
    try:
        return datetime.strptime(text, '%H:%M').time()
    except ValueError:
        return None


# reads the day and time boxes the user filled in and checks them before saving
# office: True = office hours boxes, False = meeting time boxes
# required: True = at least 1 day must be checked
def readTimes(request, office, required):
    # prefix: office hours is 'office_' and '' for class meeting time
    if office:
        prefix = 'office_'
    else:
        prefix = ''

    rows = []

    # True = no problems, False = something is wrong
    timesValid = True

    #Counts how many days the user ticked, used for making sure atleast one
    #day is picked
    daysPicked = 0

    for day in DAYS:
        # checked box sends 'on'
        checked = request.POST.get(prefix + 'day_' + day) == 'on'

        # time as text "09:05", '' if empty
        start = request.POST.get(prefix + 'start_' + day, '')
        end = request.POST.get(prefix + 'end_' + day, '')

        if checked:
            daysPicked = daysPicked + 1
            # empty time box
            if start == '' or end == '':
                timesValid = False
            # not a real time, like 'abc'
            elif toTime(start) is None or toTime(end) is None:
                timesValid = False
            # end time must be after the start time
            elif toTime(end) <= toTime(start):
                timesValid = False

        rows.append({'day': day, 'checked': checked, 'start': start, 'end': end})

    # no day checked
    if required and daysPicked == 0:
        timesValid = False

    return rows, timesValid


# turns saved times into day rows, fills the edit form
# no times = all days empty (Add Course box)
def savedRows(times):
    rows = []

    for day in DAYS:
        row = {'day': day, 'checked': False, 'start': '', 'end': ''}
        for time in times:
            if time.day == day:
                row = {'day': day, 'checked': True,
                       # Formats the saved start and end times for HTML in 24-hour format
                       'start': time.startTime.strftime('%H:%M'), 'end': time.endTime.strftime('%H:%M')}
        #adds to rows
        rows.append(row)

    return rows


# saves 1 MeetingTime row per checked day
def saveMeetingTimes(course, rows):
    for row in rows:
        if row['checked']:
            MeetingTime(course=course, day=row['day'], startTime=row['start'], endTime=row['end']).save()


# saves 1 OfficeHour row per checked day
def saveOfficeHours(course, rows):
    for row in rows:
        if row['checked']:
            OfficeHour(course=course, day=row['day'], startTime=row['start'], endTime=row['end']).save()


# students courses filter descending order & their meeting times
def getCourses(user):
    courses = Course.objects.filter(user=user).order_by('-id')

    for course in courses:
        course.times = MeetingTime.objects.filter(course=course).order_by('id')

    return courses

#course Page
@login_required
def coursesPage(request, courseId=None):
    courses = getCourses(request.user)

    selected = None
    selectedTimes = None
    selectedOfficeHours = None

    # owner only, else 404
    if courseId is not None:
        selected = get_object_or_404(Course, id=courseId, user=request.user)
        selectedTimes = MeetingTime.objects.filter(course=selected).order_by('id')
        selectedOfficeHours = OfficeHour.objects.filter(course=selected).order_by('id')

    # Add clicked saves only if form, times & office hrs are valid
    if request.method == 'POST':
        form = CourseForm(request.POST)
        rows, meetingTimesValid = readTimes(request, False, True)
        officeRows, officeHoursValid = readTimes(request, True, False)

        # True = no problems
        if form.is_valid() and meetingTimesValid and officeHoursValid:
            # commit=False: builds without saving, sets owner first
            course = form.save(commit=False)
            course.user = request.user
            course.save()

            # course saved first so times can point to it
            saveMeetingTimes(course, rows)
            saveOfficeHours(course, officeRows)
            return redirect('course_details', courseId=course.id)
    else:
        form = CourseForm()
        rows = savedRows([])
        meetingTimesValid = True
        officeRows = savedRows([])
        officeHoursValid = True

    return render(request, 'courses.html', {
        'form': form,
        'rows': rows,
        'meetingTimesValid': meetingTimesValid,
        'officeRows': officeRows,
        'officeHoursValid': officeHoursValid,
        'courses': courses,
        'selected': selected,
        'selectedTimes': selectedTimes,
        'selectedOfficeHours': selectedOfficeHours,
    })


# Same page as coursesPage, but this courses card opens up into a form so it can be changed
@login_required
def courseEditPage(request, courseId):
    # finds this course, only if you own it
    # owner only, anyone else 404
    course = get_object_or_404(Course, id=courseId, user=request.user)
    courses = getCourses(request.user)

    # instance: updates this course, not a new one
    # prefix='edit' gives the edit boxes their own ids so the labels work
    if request.method == 'POST':
        editForm = CourseForm(request.POST, instance=course, prefix='edit')
        editRows, editMeetingTimesValid = readTimes(request, False, True)
        editOfficeRows, editOfficeHoursValid = readTimes(request, True, False)

        if editForm.is_valid() and editMeetingTimesValid and editOfficeHoursValid:
            editForm.save()

            # replaces old times w/ new ones
            MeetingTime.objects.filter(course=course).delete()
            saveMeetingTimes(course, editRows)
            OfficeHour.objects.filter(course=course).delete()
            saveOfficeHours(course, editOfficeRows)
            return redirect('course_details', courseId=course.id)
    else:
        editForm = CourseForm(instance=course, prefix='edit')
        editRows = savedRows(MeetingTime.objects.filter(course=course))
        editMeetingTimesValid = True
        editOfficeHoursValid = True
        editOfficeRows = savedRows(OfficeHour.objects.filter(course=course))
        

    return render(request, 'courses.html', {
        # Add Course box stays empty
        'form': CourseForm(),
        'rows': savedRows([]),
        'meetingTimesValid': True,
        'officeRows': savedRows([]),
        'officeHoursValid': True,
        'editForm': editForm,
        'editRows': editRows,
        'editMeetingTimesValid': editMeetingTimesValid,
        'editOfficeRows': editOfficeRows,
        'editOfficeHoursValid': editOfficeHoursValid,
        'courses': courses,
        'selected': course,
        'selectedTimes': MeetingTime.objects.filter(course=course).order_by('id'),
        'selectedOfficeHours': OfficeHour.objects.filter(course=course).order_by('id'),
        'editing': course,
    })


# deletes on POST only, so a link cannot delete
@login_required
def courseDelete(request, courseId):
    # owner only, else 404
    course = get_object_or_404(Course, id=courseId, user=request.user)

    if request.method == 'POST':
        # CASCADE also deletes its times & office hrs
        course.delete()
    return redirect('courses')


# --- Calendar: not built yet, so it shows a "Coming soon" page ---
def calendar_page(request):
    return render(request, 'calendar.html')