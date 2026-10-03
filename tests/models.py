from django.db import models


class Level(models.Model):
    title = models.CharField(max_length=100)
    number = models.IntegerField()

    def __str__(self):
        return self.title


class Question(models.Model):
    level = models.ForeignKey(Level, on_delete=models.CASCADE)
    text = models.TextField()

    def __str__(self):
        return self.text


class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text

# Create your models here.
