from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from tests.models import TestResult

from .models import COINS_PER_TEST, DRAGONS, SKIN_PRICE, Pet


def _panel(request, pet, error=""):
    return render(request, "pet/pet.html", {
        "pet": pet,
        "skins": pet.skin_rows(),
        "dragons": pet.dragon_rows(),
        "wallet": pet.wallet(),
        "skin_price": SKIN_PRICE,
        "coins_per_test": COINS_PER_TEST,
        "attempts": TestResult.objects.filter(
            user=request.user
        ).order_by("-created_at")[:5],
        "error": error,
    })


@login_required
@require_GET
def pet_home(request):
    pet = Pet.objects.filter(user=request.user).first()
    if pet is None:
        return redirect("pet_create")
    return _panel(request, pet)


@login_required
@require_GET
def pet_create(request):
    if Pet.objects.filter(user=request.user).exists():
        return redirect("pet_home")
    return render(request, "pet/create.html")


@login_required
@require_POST
def pet_create_save(request):
    if Pet.objects.filter(user=request.user).exists():
        return redirect("pet_home")

    name = request.POST.get("name", "").strip()
    if not 2 <= len(name) <= 40:
        return render(request, "pet/create.html", {
            "error": "Имя должно быть от 2 до 40 символов.",
            "name": name,
        }, status=400)

    Pet.objects.create(user=request.user, name=name)
    return redirect("pet_home")


@login_required
@require_POST
def pet_buy(request):
    pet = get_object_or_404(Pet, user=request.user)
    error = pet.buy(request.POST.get("code", ""))
    return _panel(request, pet, error) if error else redirect("pet_home")


@login_required
@require_POST
def pet_equip(request):
    pet = get_object_or_404(Pet, user=request.user)
    code = request.POST.get("code", "")
    equipped = request.POST.get("equipped") == "1"
    error = pet.set_skin(code, equipped)
    return _panel(request, pet, error) if error else redirect("pet_home")


@login_required
@require_POST
def pet_dragon(request):
    pet = get_object_or_404(Pet, user=request.user)
    error = pet.set_dragon(request.POST.get("code", ""))
    return _panel(request, pet, error) if error else redirect("pet_home")
