from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from hyper.courses import get_course_or_404
from pet.models import Pet

from .models import Level, TestResult


@require_GET
def home(request):
    levels = Level.objects.order_by("course", "number", "id")
    course_slug = request.GET.get("course")
    course_title = ""

    if course_slug:
        course = get_course_or_404(course_slug)
        levels = levels.filter(course=course.value)
        course_title = course.label

    return render(request, "test/test.html", {
        "levels": levels,
        "course_title": course_title,
        "course_slug": course_slug,
    })


@require_http_methods(["GET", "POST"])
def test(request, level_id):
    level = get_object_or_404(Level, pk=level_id)
    questions = list(
        level.questions.order_by("id").prefetch_related("answers")
    )
    submitted = request.method == "POST"

    rows = []
    review = []
    score = 0
    has_errors = False
    setup_error = "" if questions else "На этом уровне пока нет вопросов."

    for number, question in enumerate(questions, start=1):
        answers = sorted(question.answers.all(), key=lambda answer: answer.pk)
        valid_ids = {str(answer.pk) for answer in answers}
        correct_answers = [answer for answer in answers if answer.is_correct]
        correct_ids = {str(answer.pk) for answer in correct_answers}
        multiple = len(correct_answers) > 1
        field_name = f"question_{question.pk}"

        if not setup_error and (len(answers) < 2 or not correct_answers):
            setup_error = (
                f"Проверьте вопрос №{number} (ID {question.pk}): "
                f"«{question.text}». Вариантов ответа: {len(answers)}, "
                f"отмечено правильных: {len(correct_answers)}. "
                "Нужно минимум два варианта и хотя бы один правильный ответ."
            )

        values = request.POST.getlist(field_name) if submitted else []
        selected_ids = set(values)
        error = ""

        if submitted:
            valid_selection = (
                bool(values)
                and len(values) == len(selected_ids)
                and selected_ids.issubset(valid_ids)
                and (multiple or len(values) == 1)
            )

            if not valid_selection:
                error = (
                    "Выберите хотя бы один вариант из списка."
                    if multiple
                    else "Выберите один вариант из списка."
                )
                has_errors = True
            else:
                is_correct = selected_ids == correct_ids
                score += int(is_correct)
                review.append({
                    "question": question.text,
                    "selected": ", ".join(
                        answer.text
                        for answer in answers
                        if str(answer.pk) in selected_ids
                    ),
                    "correct": ", ".join(
                        answer.text for answer in correct_answers
                    ),
                    "is_correct": is_correct,
                    "explanation": (question.explanation or "").strip(),
                })

        rows.append({
            "id": question.pk,
            "text": question.text,
            "field_name": field_name,
            "multiple": multiple,
            "answers": [
                {
                    "id": answer.pk,
                    "text": answer.text,
                    "checked": str(answer.pk) in selected_ids,
                }
                for answer in answers
            ],
            "error": error,
        })

    if submitted and not has_errors and not setup_error:
        total = len(questions)
        guest_results = request.session.pop("guest_test_results", [])

        attempt = TestResult.objects.create(
            user=request.user if request.user.is_authenticated else None,
            level=level,
            score=score,
            total=total,
            percentage=round(score * 100 / total, 2),
            review=review,
        )

        if request.user.is_authenticated:
            if guest_results:
                TestResult.objects.filter(
                    pk__in=guest_results,
                    user__isnull=True,
                ).update(user=request.user)

            pet = Pet.objects.filter(user=request.user).first()
            if pet is not None:
                pet.award_for_test(attempt)
        else:
            request.session["guest_test_results"] = (
                guest_results + [attempt.pk]
            )[-20:]

        return redirect("result", result_id=attempt.pk)

    return render(request, "test/level.html", {
        "level": level,
        "rows": rows,
        "setup_error": setup_error,
    }, status=400 if submitted else 200)


@require_GET
def result(request, result_id):
    attempt = get_object_or_404(
        TestResult.objects.select_related("level"),
        pk=result_id,
    )

    if attempt.user_id is not None:
        allowed = (
            request.user.is_authenticated
            and request.user.pk == attempt.user_id
        )
    else:
        allowed = attempt.pk in request.session.get("guest_test_results", [])

    if not allowed:
        raise Http404

    return render(request, "test/result.html", {"result": attempt})
