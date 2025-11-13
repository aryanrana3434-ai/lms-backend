# lms/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser):
    ROLE_STUDENT = 'student'
    ROLE_INSTRUCTOR = 'instructor'
    ROLE_CHOICES = (
        (ROLE_STUDENT, 'Student'),
        (ROLE_INSTRUCTOR, 'Instructor'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_STUDENT)

    def is_student(self):
        return self.role == self.ROLE_STUDENT

    def is_instructor(self):
        return self.role == self.ROLE_INSTRUCTOR


class Course(models.Model):
    STATE_DRAFT = 'draft'
    STATE_PUBLISHED = 'published'
    STATE_CHOICES = ((STATE_DRAFT, 'Draft'), (STATE_PUBLISHED, 'Published'))

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    instructor = models.ForeignKey('User', on_delete=models.CASCADE, related_name='courses')
    state = models.CharField(max_length=20, choices=STATE_CHOICES, default=STATE_DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted = models.BooleanField(default=False)  

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Lesson(models.Model):
    course = models.ForeignKey('Course', on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True)
    order = models.PositiveIntegerField()
    duration_minutes = models.PositiveIntegerField()
    deleted = models.BooleanField(default=False) 

    class Meta:
        unique_together = (('course', 'order'))
        ordering = ['order']

    def __str__(self):
        return f"{self.course.title} - {self.title}"


class Enrollment(models.Model):
    student = models.ForeignKey('User', on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey('Course', on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    progress_percent = models.FloatField(default=0.0)

    class Meta:
        unique_together = (('student', 'course'))

    def update_progress(self):
        total_lessons = self.course.lessons.count()
        completed_lessons = LessonCompletion.objects.filter(
            student=self.student,
            lesson__course=self.course
        ).count()

        self.progress_percent = (
            (completed_lessons / total_lessons) * 100 if total_lessons > 0 else 0
        )
        self.save()

class LessonCompletion(models.Model):
    student = models.ForeignKey('User', on_delete=models.CASCADE, related_name='lesson_completions')
    lesson = models.ForeignKey('Lesson', on_delete=models.CASCADE, related_name='completions')
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (('student', 'lesson'),)

    def mark_complete(self):
        if not self.completed:
            self.completed = True
            self.completed_at = timezone.now()
            self.save()
