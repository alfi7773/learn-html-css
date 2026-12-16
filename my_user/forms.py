from django import forms


class LoginForm(forms.Form):
    username = forms.CharField(
        label="Логин",
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "autofocus": True,
                "autocomplete": "username",
                "placeholder": "Логин",
            }
        ),
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(
            attrs={
                "autocomplete": "current-password",
                "placeholder": "Пароль",
            }
        ),
    )
    remember_me = forms.BooleanField(
        label="Запомнить меня",
        required=False,
        initial=True,
    )

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request

    def clean(self):
        cleaned = super().clean()
        username = cleaned.get("username")
        password = cleaned.get("password")

        if username and password and self.request is not None:
            from django.contrib.auth import authenticate

            user = authenticate(
                self.request,
                username=username,
                password=password,
            )
            if user is None:
                raise forms.ValidationError("Неверный логин или пароль.")
            cleaned["user"] = user

        return cleaned


class RegisterForm(forms.Form):
    username = forms.CharField(
        label="Логин",
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "autofocus": True,
                "autocomplete": "username",
                "placeholder": "Логин",
            }
        ),
    )
    password1 = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(
            attrs={
                "autocomplete": "new-password",
                "placeholder": "Пароль",
            }
        ),
    )
    password2 = forms.CharField(
        label="Повторите пароль",
        widget=forms.PasswordInput(
            attrs={
                "autocomplete": "new-password",
                "placeholder": "Повторите пароль",
            }
        ),
    )

    def clean_username(self):
        from django.contrib.auth import get_user_model

        username = self.cleaned_data["username"].strip()

        if len(username) < 3:
            raise forms.ValidationError("Логин должен быть не короче 3 символов.")

        if get_user_model().objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Такой логин уже занят.")

        return username

    def clean(self):
        cleaned = super().clean()
        first = cleaned.get("password1")
        second = cleaned.get("password2")

        if first and second and first != second:
            raise forms.ValidationError("Пароли не совпадают.")

        if first:
            from django.contrib.auth.password_validation import validate_password
            from django.core.exceptions import ValidationError

            try:
                validate_password(first)
            except ValidationError as error:
                raise forms.ValidationError(list(error.messages))

        return cleaned
