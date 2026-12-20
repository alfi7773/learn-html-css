from django.contrib import admin

from .models import Card, MoreAboutThemes, Section, Themes


@admin.register(Themes)
class ThemesAdmin(admin.ModelAdmin):
    list_display = ("title", "course")
    list_filter = ("course",)
    search_fields = ("title", "description")


@admin.register(MoreAboutThemes)
class MoreAboutThemesAdmin(admin.ModelAdmin):
    list_display = ("__str__", "compount")
    search_fields = ("description", "more_descriptoin", "compount__title")


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ("__str__", "user")
    search_fields = ("name",)


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ("title", "section", "user")
    list_filter = ("section",)
    search_fields = ("title",)
