# core/models.py

from django.db import models
from django.contrib.auth.models import User


class AcademicRecord(models.Model):
    CATEGORY_CHOICES = [
        ("course_based", "Course Based"),
        ("semester_manual", "Semester Manual"),
        ("level_aggregate", "Level Aggregate"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    total_units = models.PositiveIntegerField()
    total_points = models.FloatField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.name} ({self.category})"

    @property
    def gpa(self):
        if self.total_units == 0:
            return 0.0
        return round(self.total_points / self.total_units, 2)


class Course(models.Model):
    record = models.ForeignKey(
        AcademicRecord, on_delete=models.CASCADE, related_name="courses"
    )
    course_code = models.CharField(max_length=20)
    unit = models.PositiveIntegerField()
    score = models.PositiveIntegerField()
    grade_point = models.FloatField()

    def __str__(self):
        return f"{self.course_code} - {self.unit} units - {self.grade_point} GP"