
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

    questions = Question.objects.filter(level=level).prefetch_related('answers')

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
