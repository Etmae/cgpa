# core/admin.py

from django.contrib import admin
from .models import AcademicRecord, Course

class CourseInline(admin.TabularInline):
    model = Course
    extra = 0

@admin.register(AcademicRecord)
class AcademicRecordAdmin(admin.ModelAdmin):
    list_display = ["user", "name", "category", "total_units", "gpa", "created_at"]
    inlines = [CourseInline]

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ["course_code", "unit", "score", "grade_point", "record"]