
from django.shortcuts import render, get_object_or_404, redirect
from django.db import transaction

from .models import Level, Question, Answer, TestResult


def home(request):
    levels = Level.objects.all().order_by('number')

    return render(request, 'test/test.html', {
        'levels': levels
    })


def test(request, level_id):
    level = get_object_or_404(Level, id=level_id)

    questions = Question.objects.filter(
        level=level
    ).prefetch_related('answers')

    if request.method == 'POST':

        score = 0
        total = questions.count()

        with transaction.atomic():

            for question in questions:

                answer_id = request.POST.get(
                    f'question_{question.id}'
                )

                answer = Answer.objects.filter(
                    id=answer_id,
                    question=question,
                    is_correct=True
                ).first()

                if answer:
                    score += 1

            percentage = 0

            if total > 0:
                percentage = round(score / total * 100, 2)

            result = TestResult.objects.create(
                user=request.user if request.user.is_authenticated else None,
                level=level,
                score=score,
                total=total,
                percentage=percentage
            )

        return redirect('result', result_id=result.id)

    return render(request, 'test/level.html', {
        'level': level,
        'questions': questions
    })


def result(request, result_id):
    result = get_object_or_404(
        TestResult,
        id=result_id
    )

    return render(request, 'test/result.html', {
        'result': result
    })
