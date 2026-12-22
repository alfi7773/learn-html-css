from collections import defaultdict

from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from tests.models import TestResult

from .forms import LoginForm, RegisterForm
from .study_models import StudyGroup, StudyProfile
from fractions import Fraction



def _safe_next(request):
    target = request.POST.get("next") or request.GET.get("next") or ""
    if url_has_allowed_host_and_scheme(
        target,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return target
    return ""


@require_http_methods(["GET", "POST"])
def login_view(request):
    target = _safe_next(request)
    if request.user.is_authenticated:
        return redirect(target or reverse("tests"))

    form = LoginForm(
        request,
        data=request.POST if request.method == "POST" else None,
    )

    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        request.session.set_expiry(
            30 * 24 * 60 * 60 if form.cleaned_data["remember_me"] else 0
        )
        return redirect(target or reverse("tests"))

    return render(request, "my_user/login.html", {
        "form": form,
        "next": target,
    })


@require_http_methods(["GET", "POST"])
def register_view(request):
    target = _safe_next(request)
    if request.user.is_authenticated:
        return redirect(target or reverse("progress"))

    form = RegisterForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST" and form.is_valid():
        group = form.cleaned_data.get("study_group")

        try:
            with transaction.atomic():
                user = form.save()
                StudyProfile.objects.create(user=user, group=group)
        except IntegrityError:
            if form._meta.model.objects.filter(
                username=form.cleaned_data["username"]
            ).exists():
                form.add_error("username", "Этот логин уже занят.")
            else:
                raise
        else:
            login(request, user)
            request.session.set_expiry(0)
            return redirect(target or reverse("progress"))

    return render(request, "my_user/register.html", {
        "form": form,
        "next": target,
    })


@require_POST
def logout_view(request):
    logout(request)
    return redirect("tests")


def _attempts():
    return TestResult.objects.select_related("level").order_by(
        "-created_at", "-pk"
    )


def _summarize(attempts):
    latest_by_level = {}

    for attempt in attempts:
        if attempt.total > 0:
            latest_by_level.setdefault(attempt.level_id, attempt)

    levels = sorted(
        latest_by_level.values(),
        key=lambda attempt: (attempt.level.number, attempt.level_id),
    )

    summary = {"strong": [], "practice": [], "developing": []}

    for attempt in levels:
        if attempt.score * 100 >= attempt.total * 80:
            summary["strong"].append(attempt)
        elif attempt.score * 100 < attempt.total * 60:
            summary["practice"].append(attempt)
        else:
            summary["developing"].append(attempt)

    return summary


def _teacher_groups(user):
    groups = StudyGroup.objects.all()
    if user.is_superuser:
        return groups
    if user.has_perm("my_user.view_group_progress"):
        return groups.filter(teachers=user)
    return groups.none()


@login_required(login_url="login")
@require_GET
def progress(request):
    profile = (
        StudyProfile.objects.select_related("group")
        .filter(user=request.user)
        .first()
    )
    attempts = list(_attempts().filter(user=request.user))

    return render(request, "my_user/progress.html", {
        "profile": profile,
        "summary": _summarize(attempts),
        "attempt_count": len(attempts),
        "recent_attempts": attempts[:10],
        "teacher_groups": _teacher_groups(request.user),
    })


@login_required(login_url="login")
@require_GET
def group_progress(request, group_id):
    group = get_object_or_404(_teacher_groups(request.user), pk=group_id)
    profiles = list(
        group.students.select_related("user").order_by("user__username")
    )
    user_ids = [profile.user_id for profile in profiles]

    counts = {
        row["user_id"]: row["total"]
        for row in TestResult.objects.filter(user_id__in=user_ids)
        .order_by()
        .values("user_id")
        .annotate(total=Count("id"))
    }

    attempts_by_user = defaultdict(list)
    seen = set()

    for attempt in _attempts().filter(user_id__in=user_ids, total__gt=0):
        key = (attempt.user_id, attempt.level_id)
        if key not in seen:
            seen.add(key)
            attempts_by_user[attempt.user_id].append(attempt)

    students = [
        {
            "name": profile.user.get_username(),
            "attempt_count": counts.get(profile.user_id, 0),
            "summary": _summarize(attempts_by_user[profile.user_id]),
        }
        for profile in profiles
    ]

    return render(request, "my_user/group_progress.html", {
        "group": group,
        "students": students,
    })

@login_required(login_url="login")
@require_GET
def leaderboard(request):
    latest = {}
    attempts = (
        _attempts()
        .filter(
            total__gt=0,
            user__is_active=True,
            user__is_staff=False,
            user__is_superuser=False,
        )
        .select_related("user")
    )

    for attempt in attempts.iterator():
        key = (attempt.user_id, attempt.level_id)
        latest.setdefault(key, attempt)

    by_student = {}
    for attempt in latest.values():
        row = by_student.setdefault(attempt.user_id, {
            "user_id": attempt.user_id,
            "name": attempt.user.get_username(),
            "points": Fraction(0),
            "level_count": 0,
        })
        row["points"] += Fraction(attempt.score * 100, attempt.total)
        row["level_count"] += 1

    ranking = list(by_student.values())
    for row in ranking:
        row["average"] = row["points"] / row["level_count"]
        row["percent"] = float(row["average"])

    ranking.sort(key=lambda row: (
        -row["average"],
        -row["level_count"],
        row["name"].casefold(),
        row["user_id"],
    ))

    previous = None
    place = 0

    for position, row in enumerate(ranking, start=1):
        rank_key = (row["average"], row["level_count"])
        if rank_key != previous:
            place = position
            previous = rank_key
        row["place"] = place

    return render(request, "my_user/leaderboard.html", {
        "my_rank": by_student.get(request.user.pk),
        "ranking": ranking[:20],
        "ranked_count": len(ranking),
    })
