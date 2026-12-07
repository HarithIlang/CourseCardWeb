"""Database tables for the CourseCard app: one Course row for each course a student adds,
one MeetingTime row for each day that course meets,
and one OfficeHour row for each day the professor has office hours."""

from django.db import models
from django.contrib.auth.models import User


class Course(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)   # the owner; deleting a student deletes their courses
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=100)
    building = models.CharField(max_length=50)
    room = models.CharField(max_length=20)
    professorName = models.CharField(max_length=100)
    officeLocation = models.CharField(max_length=100, blank=True)  # blank=True: optional, can be left empty

    def __str__(self):
        return self.code    # how a course is named on the admin page, like 'CSC 226'


# One row for each day a course meets, so every day can have its own start and end time.
# A course that meets Tue 9:05 to 10:20 and Thu 2:30 to 4:20 has two rows.
class MeetingTime(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)   # deleting a course deletes its meeting times
    day = models.CharField(max_length=3)                            # 'Mon', 'Tue' ... 'Sat'
    startTime = models.TimeField()
    endTime = models.TimeField()

    def __str__(self):
        return self.course.code + ' ' + self.day


# One row for each day the professor has office hours, the same way as MeetingTime.
# Office hours are optional, so a course can have no rows here.
class OfficeHour(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)   # deleting a course deletes its office hours
    day = models.CharField(max_length=3)                            # 'Mon', 'Tue' ... 'Sat'
    startTime = models.TimeField()
    endTime = models.TimeField()

    def __str__(self):
        return self.course.code + ' office hours ' + self.day
