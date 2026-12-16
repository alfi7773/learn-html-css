from django.shortcuts import render

def base_html(request):
    return render(request, 'index.html')

def css_part(request):
    return render(request, 'css.html')

# Create your views here.
