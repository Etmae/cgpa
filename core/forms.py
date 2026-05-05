# core/forms.py

from django import forms


class CourseForm(forms.Form):
    semester_name = forms.CharField(
        max_length=100,
        strip=True,
        error_messages={"required": "Semester name is required."}
    )


class ManualEntryForm(forms.Form):
    manual_name = forms.CharField(
        max_length=100,
        strip=True,
        error_messages={"required": "Name is required."}
    )
    manual_gpa = forms.FloatField(
        min_value=0.0,
        max_value=5.0,
        error_messages={
            "required": "GPA is required.",
            "min_value": "GPA cannot be below 0.",
            "max_value": "GPA cannot exceed 5.",
        }
    )
    manual_units = forms.IntegerField(
        min_value=1,
        error_messages={
            "required": "Total units is required.",
            "min_value": "Units must be at least 1.",
        }
    )