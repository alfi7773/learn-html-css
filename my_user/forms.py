from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .study_models import StudyGroup


User = get_user_model()


class LoginForm(AuthenticationForm):
    username = AuthenticationForm.base_fields["username"]
    password = forms.CharField(
        label="Пароль",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )
    remember_me = forms.BooleanField(
        label="Запомнить меня",
        required=False,
        initial=True,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Логин"


class RegisterForm(UserCreationForm):
    SOLO = "solo"
    GROUP = "group"

    study_mode = forms.ChoiceField(
        label="Как ты обучаешься?",
        choices=[
            (SOLO, "Обучаюсь сам"),
            (GROUP, "Обучаюсь в группе"),
        ],
        widget=forms.RadioSelect,
        initial=SOLO,
    )
    study_group = forms.ModelChoiceField(
        label="Учебная группа",
        queryset=StudyGroup.objects.none(),
        required=False,
        empty_label="Выбери группу",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Логин"
        self.fields["password1"].label = "Пароль"
        self.fields["password2"].label = "Повтори пароль"
        self.fields["study_group"].queryset = StudyGroup.objects.filter(
            is_open=True
        )

    def clean(self):
        cleaned = super().clean()
        mode = cleaned.get("study_mode")

        if mode == self.GROUP:
            if "study_group" not in self.errors and not cleaned.get("study_group"):
                self.add_error("study_group", "Выбери открытую учебную группу.")
        elif mode == self.SOLO:
            cleaned["study_group"] = None

        return cleaned
