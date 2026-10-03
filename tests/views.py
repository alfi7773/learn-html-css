from django.shortcuts import render
from .models import Level, Question


def home(request):
    levels = Level.objects.all()
    return render(request, "index.html.html", {"levels": levels})


def test(request, level_id):
    level = Level.objects.get(id=level_id)
    questions = Question.objects.filter(level=level)

    return render(request, "test.html", {
        "level": level,
        "questions": questions
    })


# Create your views here.
