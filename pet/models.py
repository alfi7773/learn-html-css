from django.conf import settings
from django.db import models

from tests.models import TestResult

COINS_PER_TEST = 50
SKIN_PRICE = 10

SKINS = [
    ("hat", "Шляпа"),
    ("glasses", "Очки"),
    ("cape", "Плащ"),
    ("boots", "Сапоги"),
    ("wings", "Крылья"),
]


class Pet(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pet",
    )
    name = models.CharField("имя персонажа", max_length=40)
    coins = models.PositiveIntegerField("монеты", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.coins} монет)"

    @property
    def owned_codes(self):
        return set(
            self.items.values_list("code", flat=True)
        )

    def unlocked_skins(self):
        owned = self.owned_codes
        return [{"code": code, "title": title, "owned": code in owned}
                for code, title in SKINS]

    def buy(self, code):
        """Покупает элемент. Возвращает текст ошибки или пустую строку."""
        if code not in dict(SKINS):
            return "Такого элемента нет."
        if code in self.owned_codes:
            return "Этот элемент уже открыт."
        if self.coins < SKIN_PRICE:
            return "Не хватает монет."
        self.coins -= SKIN_PRICE
        self.save(update_fields=["coins"])
        PetItem.objects.create(pet=self, code=code)
        return ""

    def award_for_test(self, attempt):
        """Начисляет 50 монет один раз за попытку."""
        if attempt.user_id != self.user_id:
            return 0
        _, created = PetReward.objects.get_or_create(
            pet=self, attempt=attempt
        )
        if not created:
            return 0
        self.coins += COINS_PER_TEST
        self.save(update_fields=["coins"])
        return COINS_PER_TEST


class PetItem(models.Model):
    pet = models.ForeignKey(
        Pet, on_delete=models.CASCADE, related_name="items"
    )
    code = models.CharField(max_length=20)
    bought_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("pet", "code")

    def __str__(self):
        return f"{self.pet.name}: {self.code}"


class PetReward(models.Model):
    pet = models.ForeignKey(
        Pet, on_delete=models.CASCADE, related_name="rewards"
    )
    attempt = models.OneToOneField(
        TestResult, on_delete=models.CASCADE, related_name="pet_reward"
    )
    created_at = models.DateTimeField(auto_now_add=True)
