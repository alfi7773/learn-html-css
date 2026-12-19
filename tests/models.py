from django.conf import settings
from django.db import models
from hyper.courses import Course



class Level(models.Model):
    title = models.CharField(max_length=100)
    number = models.IntegerField()
    course = models.CharField(
        "Курс",
        max_length=20,
        choices=Course.choices,
        default=Course.HTML,
        db_index=True,
    )


    def __str__(self):
        return self.title


class Question(models.Model):
    level = models.ForeignKey(
        Level,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    text = models.TextField()
    explanation = models.TextField(
        "Объяснение правильного ответа",
        blank=True,
        help_text="Этот текст появится в разборе, если ученик ошибётся.",
    )

    def __str__(self):
        return self.text


class Answer(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="answers",
    )
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text


class TestResult(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    level = models.ForeignKey(
        Level,
        on_delete=models.CASCADE,
        related_name="results",
    )
    score = models.PositiveIntegerField(default=0)
    total = models.PositiveIntegerField(default=0)
    percentage = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    review = models.JSONField(default=list, blank=True, editable=False)

    def __str__(self):
        return f"{self.level.title} - {self.score}/{self.total}"
