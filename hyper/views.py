from django.shortcuts import render
from .models import Themes, MoreAboutThemes

def base_html(request):
    return render(request, 'index.html')

def css_part(request):
    return render(request, 'css.html')

def themes(request):
    themes = Themes.objects.all()

    return render(request, 'themes.html', context={
        'themes':themes,
    })

# Create your views here.
