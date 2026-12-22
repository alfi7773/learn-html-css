from django.conf import settings
from django.db import models


class Exam(models.Model):
    level = models.OneToOneField('tests.Level', on_delete=models.PROTECT)
    minutes = models.PositiveSmallIntegerField(default=15)
    published = models.BooleanField(default=False)

    def __str__(self):
        return str(self.level)


class Attempt(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.PROTECT)
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    deadline = models.DateTimeField()
    questions = models.JSONField()
    answers = models.JSONField(default=dict)
    warnings = models.JSONField(default=dict)
    finished = models.DateTimeField(null=True, blank=True)
    score = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=('exam', 'student'), name='final_exam_one_per_student')]
