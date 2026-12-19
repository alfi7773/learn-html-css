from django.contrib import admin

from .models import Post, Reply


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("__str__", "author", "has_image", "created_at")
    search_fields = ("text", "author__username")
    list_select_related = ("author",)


@admin.register(Reply)
class ReplyAdmin(admin.ModelAdmin):
    list_display = ("__str__", "author", "post", "created_at")
    search_fields = ("text", "author__username")
    list_select_related = ("author", "post")
