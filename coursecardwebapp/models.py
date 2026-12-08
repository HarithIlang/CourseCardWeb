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


#---Different times Fix---

# MeetingTime table
class MeetingTime(models.Model):
    #columns
    startTime = models.TimeField()
    endTime = models.TimeField()

    #  Setting foreign key & deleting a Course deletes its meeting times
    course = models.ForeignKey(Course, on_delete=models.CASCADE)

    # char day max 3 letters "Mon, Tue, Wed"
    day = models.CharField(max_length=3)

    #Return course code and day
    def __str__(self):
        return self.course.code + ' ' + self.day


# office-hours & day Table (optional input)
class OfficeHour(models.Model):

    # columns
    startTime = models.TimeField()
    endTime = models.TimeField()

    #  Setting foreign key & deleting a Course deletes its office hrs times
    course = models.ForeignKey(Course, on_delete=models.CASCADE)

    # char day max 3 letters "Mon, Tue, Wed"
    day = models.CharField(max_length=3)


    #returns course code, office hours and the day
    def __str__(self):
        return self.course.code + ' office hours ' + self.day
