from django.conf import settings
from django.db import models


class StudyGroup(models.Model):
    name = models.CharField("Название", max_length=100, unique=True)
    is_open = models.BooleanField("Открыта для регистрации", default=True)
    teachers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        verbose_name="Преподаватели",
        related_name="teaching_study_groups",
        blank=True,
    )

    class Meta:
        ordering = ("name",)
        verbose_name = "Учебная группа"
        verbose_name_plural = "Учебные группы"
        permissions = [
            ("view_group_progress", "Может просматривать прогресс учебной группы"),
        ]

    def __str__(self):
        return self.name


class StudyProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        verbose_name="Ученик",
        on_delete=models.CASCADE,
        related_name="study_profile",
    )
    group = models.ForeignKey(
        StudyGroup,
        verbose_name="Учебная группа",
        on_delete=models.SET_NULL,
        related_name="students",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Профиль ученика"
        verbose_name_plural = "Профили учеников"

    def __str__(self):
        return self.user.get_username()
