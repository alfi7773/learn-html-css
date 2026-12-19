from django.db import models
from django.http import Http404


class Course(models.TextChoices):
    HTML = "html", "HTML"
    CSS = "css", "CSS"
    JAVASCRIPT = "javascript", "JavaScript"
    PYTHON = "python", "Python"


COURSE_DESCRIPTIONS = {
    Course.HTML: "Структура страницы, семантические теги и формы.",
    Course.CSS: "Стили, Flexbox, Grid и адаптивная вёрстка.",
    Course.JAVASCRIPT: "Основы языка, события и работа с DOM.",
    Course.PYTHON: "Переменные, условия, циклы и функции.",
}


def get_course_or_404(slug):
    try:
        return Course(slug)
    except ValueError:
        raise Http404("Такого курса нет.") from None
