# core/views.py

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import logout as auth_logout

from .models import AcademicRecord, Course
from .utils import get_grade_point, compute_cgpa
from .forms import CourseForm, ManualEntryForm
from .utils import generate_pdf
from django.http import HttpResponse



def healthz(request):
    """Low-overhead endpoint for uptime monitoring."""
    return HttpResponse("ok", status=200)


def landing(request):
    return render(request, "landing.html")


def signup(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            return render(request, "signup.html", {"error": "Username already exists."})

        User.objects.create_user(username=username, password=password)
        return redirect("login")

    return render(request, "signup.html")


def logout_view(request):
    auth_logout(request)
    return redirect("login")



@login_required
def dashboard(request):
    records = AcademicRecord.objects.filter(user=request.user)
    cgpa, total_units, _ = compute_cgpa(records)

    context = {
        "records": records,
        "cgpa": cgpa,
        "total_units": total_units,
        "error": None,
        "success": None,
    }

    if request.method == "POST":
        mode = request.POST.get("mode")

        try:
            if mode == "course":
                _handle_course_mode(request, context)
            elif mode in ("semester", "level"):
                category = "semester_manual" if mode == "semester" else "level_aggregate"
                _handle_manual_mode(request, context, category=category)
            else:
                context["error"] = "Invalid mode selected."

        except (ValueError, TypeError) as e:
            context["error"] = str(e)

        # Recompute after potential new record
        records = AcademicRecord.objects.filter(user=request.user)
        cgpa, total_units, _ = compute_cgpa(records)
        context["records"] = records
        context["cgpa"] = cgpa
        context["total_units"] = total_units

    return render(request, "dashboard.html", context)


def _handle_course_mode(request, context):
    form = CourseForm(request.POST)

    if not form.is_valid():
        raise ValueError(next(iter(form.errors.values()))[0])

    name = form.cleaned_data["semester_name"]
    codes = request.POST.getlist("course_code[]")
    units = request.POST.getlist("unit[]")
    scores = request.POST.getlist("score[]")

    if not codes:
        raise ValueError("Add at least one course.")

    total_units = 0
    total_points = 0.0
    courses_data = []

    for code, unit, score in zip(codes, units, scores):
        code = code.strip()
        if not code:
            raise ValueError("Course code cannot be empty.")

        unit = int(unit)
        score = int(score)

        if unit <= 0:
            raise ValueError(f"Unit for {code} must be greater than zero.")
        if score < 0 or score > 100:
            raise ValueError(f"Score for {code} must be between 0 and 100.")

        gp = get_grade_point(score)
        total_units += unit
        total_points += unit * gp
        courses_data.append((code, unit, score, gp))

    record = AcademicRecord.objects.create(
        user=request.user,
        name=name,
        total_units=total_units,
        total_points=total_points,
        category="course_based",
    )

    Course.objects.bulk_create([
        Course(
            record=record,
            course_code=code,
            unit=unit,
            score=score,
            grade_point=gp,
        )
        for code, unit, score, gp in courses_data
    ])

    context["success"] = f"'{name}' saved successfully."


def _handle_manual_mode(request, context, category):
    form = ManualEntryForm(request.POST)

    if not form.is_valid():
        raise ValueError(next(iter(form.errors.values()))[0])

    name = form.cleaned_data["manual_name"]
    gpa = form.cleaned_data["manual_gpa"]
    units = form.cleaned_data["manual_units"]
    total_points = gpa * units

    AcademicRecord.objects.create(
        user=request.user,
        name=name,
        total_units=units,
        total_points=total_points,
        category=category,
    )

    context["success"] = f"'{name}' saved successfully."

@login_required
def profile(request):
    records = AcademicRecord.objects.filter(user=request.user).prefetch_related("courses")
    cgpa, total_units, total_points = compute_cgpa(records)

    context = {
        "records": records,
        "cgpa": cgpa,
        "total_units": total_units,
    }
    return render(request, "profile.html", context)


@login_required
def delete_record(request, record_id):
    if request.method == "POST":
        try:
            record = AcademicRecord.objects.get(id=record_id, user=request.user)
            record.delete()
        except AcademicRecord.DoesNotExist:
            pass
    return redirect("profile")


@login_required
def export_pdf(request):
    records = AcademicRecord.objects.filter(
        user=request.user
    ).prefetch_related("courses")

    if not records.exists():
        return redirect("profile")

    pdf = generate_pdf(request.user, records)

    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="{request.user.username}_cgpa_report.pdf"'
    )
    return response