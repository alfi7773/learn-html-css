from django.contrib.auth.models import User
from django.db import models
from imagekit.models import ProcessedImageField
from imagekit.processors import ResizeToFit

from hyper.courses import Course


class Section(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.name


class Card(models.Model):
    title = models.CharField(max_length=200)
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.title


class Themes(models.Model):
    class Meta:
        verbose_name = "theme"
        verbose_name_plural = "themes"

    title = models.CharField("название темы", max_length=100)
    description = models.TextField("подробнее о теме")
    course = models.CharField(
        "Курс",
        max_length=20,
        choices=Course.choices,
        default=Course.HTML,
        db_index=True,
    )

    def __str__(self):
        return f"{self.get_course_display()}: {self.title}"


class MoreAboutThemes(models.Model):
    class Meta:
        verbose_name = "more"
        verbose_name_plural = "more"

    compount = models.ForeignKey(
        verbose_name="подробнее",
        to="hyper.Themes",
        on_delete=models.CASCADE,
        related_name="details",
    )
    description = models.TextField("описание")
    image = ProcessedImageField(
        verbose_name="изображение с объяснением",
        upload_to="themes/",
        processors=[ResizeToFit(1200, 1200)],
        format="JPEG",
        options={"quality": 80, "optimize": True},
        blank=True,
        null=True,
    )


    more_descriptoin = models.TextField(
        "подробное объяснение", blank=True, null=True
    )

    def __str__(self):
        return f"Подробнее о «{self.compount.title}»"
