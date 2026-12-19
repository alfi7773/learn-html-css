from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods

from .forms import PostForm, ReplyForm
from .models import Post, Reply


@login_required(login_url="login")
@never_cache
@require_http_methods(["GET", "POST"])
def feed(request):
    submitted = request.method == "POST"
    form = PostForm(
        request.POST if submitted else None,
        request.FILES if submitted else None,
    )

    if submitted and form.is_valid():
        image = form.cleaned_data["image"]
        post = Post.objects.create(
            author=request.user,
            text=form.cleaned_data["text"],
            image=image,
            has_image=image is not None,
        )
        return redirect("community:thread", post_id=post.pk)

    posts = (
        Post.objects.select_related("author")
        .defer("image")
        .annotate(reply_count=Count("replies"))
    )
    page = Paginator(posts, 15).get_page(request.GET.get("page"))

    return render(request, "community/feed.html", {"form": form, "page": page})


@login_required(login_url="login")
@never_cache
@require_http_methods(["GET", "POST"])
def thread(request, post_id):
    post = get_object_or_404(
        Post.objects.select_related("author").defer("image"),
        pk=post_id,
    )
    submitted = request.method == "POST"
    form = ReplyForm(request.POST if submitted else None)

    if submitted and form.is_valid():
        Reply.objects.create(
            post=post,
            author=request.user,
            text=form.cleaned_data["text"],
        )
        return redirect("community:thread", post_id=post.pk)

    return render(request, "community/thread.html", {
        "post": post,
        "form": form,
        "replies": post.replies.select_related("author"),
    })


@login_required(login_url="login")
@never_cache
@require_GET
def post_image(request, post_id):
    post = get_object_or_404(
        Post.objects.only("image"),
        pk=post_id,
        has_image=True,
        image__isnull=False,
    )

    response = HttpResponse(bytes(post.image), content_type="image/jpeg")
    response["X-Content-Type-Options"] = "nosniff"
    return response
