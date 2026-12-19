from django.contrib import admin

from .study_models import StudyGroup, StudyProfile


@admin.register(StudyGroup)
class StudyGroupAdmin(admin.ModelAdmin):
    list_display = ("name", "is_open")
    list_filter = ("is_open",)
    search_fields = ("name",)
    filter_horizontal = ("teachers",)


@admin.register(StudyProfile)
class StudyProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "group")
    list_filter = ("group",)
    search_fields = ("user__username",)
    raw_id_fields = ("user",)

# Register your models here.
