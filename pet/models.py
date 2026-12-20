from django.conf import settings
from django.db import models

from tests.models import TestResult

COINS_PER_TEST = 50
SKIN_PRICE = 10

SKINS = [
    ("horns", "Рога"),
    ("wings", "Крылья"),
    ("armor", "Броня"),
    ("tail", "Хвост"),
    ("crown", "Корона"),
]

# Шкуры драконов: выбираются бесплатно, купленные элементы остаются.
DRAGONS = [
    ("ember", "Угольный", "#4a0d0d", "#ff5a3c"),
    ("jade", "Изумрудный", "#0d3a24", "#4ade9b"),
    ("storm", "Грозовой", "#141a3a", "#7aa2ff"),
    ("bone", "Костяной", "#3a352b", "#f2e6c9"),
]


class Pet(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pet",
    )
    name = models.CharField("имя дракона", max_length=40)
    dragon = models.CharField(
        "Шкура дракона",
        max_length=20,
        choices=[(code, title) for code, title, _, _ in DRAGONS],
        default="ember",
    )
    coins = models.PositiveIntegerField("монеты", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.coins} монет)"

    @property
    def owned_codes(self):
        return set(self.items.values_list("code", flat=True))

    @property
    def equipped_codes(self):
        return set(
            self.items.filter(equipped=True).values_list("code", flat=True)
        )

    def wallet(self):
        """Сколько монет начислено, потрачено и осталось."""
        earned = self.rewards.count() * COINS_PER_TEST
        spent = self.items.count() * SKIN_PRICE
        return {
            "earned": earned,
            "spent": spent,
            "balance": self.coins,
        }

    def skin_rows(self):
        owned = self.owned_codes
        equipped = self.equipped_codes
        return [
            {
                "code": code,
                "title": title,
                "owned": code in owned,
                "equipped": code in equipped,
            }
            for code, title in SKINS
        ]

    def dragon_rows(self):
        return [
            {
                "code": code,
                "title": title,
                "primary": primary,
                "accent": accent,
                "active": code == self.dragon,
            }
            for code, title, primary, accent in DRAGONS
        ]

    def spend(self, coins):
        """Списывает монеты. Возвращает False, если их не хватает."""
        if coins <= 0 or self.coins < coins:
            return False
        self.coins -= coins
        self.save(update_fields=["coins"])
        return True

    def buy(self, code):
        if code not in dict(SKINS):
            return "Такого элемента нет."
        if code in self.owned_codes:
            return "Этот элемент уже открыт."
        if not self.spend(SKIN_PRICE):
            return "Не хватает монет."
        PetItem.objects.create(pet=self, code=code, equipped=True)
        return ""

    def set_skin(self, code, equipped):
        """Надевает или снимает элемент. Монеты не возвращаются."""
        item = self.items.filter(code=code).first()
        if item is None:
            return "Сначала купи этот элемент."
        item.equipped = equipped
        item.save(update_fields=["equipped"])
        return ""

    def set_dragon(self, code):
        if code not in dict((c, t) for c, t, _, _ in DRAGONS):
            return "Такого дракона нет."
        self.dragon = code
        self.save(update_fields=["dragon"])
        return ""

    def award_for_test(self, attempt):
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
    equipped = models.BooleanField("Надет", default=True)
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
