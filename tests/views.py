from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from pet.models import Pet
from hyper.courses import get_course_or_404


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
    setup_error = ""

    if not questions:
        setup_error = "На этом уровне пока нет вопросов."

    for question in questions:
        answers = sorted(question.answers.all(), key=lambda answer: answer.pk)
        by_id = {str(answer.pk): answer for answer in answers}
        correct_answers = [answer for answer in answers if answer.is_correct]
        field_name = f"question_{question.pk}"

        if not setup_error and (len(answers) < 2 or len(correct_answers) != 1):
            setup_error = (
                f"Проверьте вопрос №{len(rows) + 1} (ID {question.pk}): "
                f"«{question.text}». Вариантов ответа: {len(answers)}, "
                f"отмечено правильных: {len(correct_answers)}. "
                "Нужно минимум два варианта и ровно один правильный."
            )

        values = request.POST.getlist(field_name) if submitted else []
        selected = by_id.get(values[0]) if len(values) == 1 else None
        error = ""

        if submitted:
            if selected is None:
                error = "Выберите один из вариантов для этого вопроса."
                has_errors = True
            elif len(correct_answers) == 1:
                correct = correct_answers[0]
                is_correct = selected.pk == correct.pk
                score += int(is_correct)
                review.append({
                    "question": question.text,
                    "selected": selected.text,
                    "correct": correct.text,
                    "is_correct": is_correct,
                    "explanation": question.explanation.strip(),
                })

        rows.append({
            "id": question.pk,
            "text": question.text,
            "field_name": field_name,
            "answers": answers,
            "selected_id": selected.pk if selected else None,
            "error": error,
        })

    if submitted and not has_errors and not setup_error:
        total = len(questions)

        # Переносим гостевые попытки на пользователя после входа.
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

    return render(
        request,
        "test/level.html",
        {
            "level": level,
            "rows": rows,
            "setup_error": setup_error,
        },
        status=400 if submitted else 200,
    )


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
