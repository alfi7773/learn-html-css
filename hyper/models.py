from django.db import models

from django.contrib.auth.models import User

class Section(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

class Card(models.Model):
    title = models.CharField(max_length=200)
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

class Themes(models.Model):

    class Meta:
        verbose_name_plural = "themes"
        verbose_name = "theme"

    title = models.CharField("название темы", max_length=100)
    description = models.TextField("подробнее о теме")

class MoreAboutThemes(models.Model):

    class Meta:
        verbose_name = "more"

    compount = models.ForeignKey(verbose_name="подробнее", to='hyper.Themes', on_delete=models.CASCADE)
    description = models.TextField("описание")
    image = models.ImageField("изображение с объяснением", upload_to='media/', blank=True, null=True)
    more_descriptoin = models.TextField("подробное объяснение", blank=True, null=True)



# Create your models here.
