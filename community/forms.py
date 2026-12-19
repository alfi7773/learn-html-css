from io import BytesIO

from django import forms
from PIL import Image, ImageOps, UnidentifiedImageError


class PostForm(forms.Form):
    text = forms.CharField(
        label="Публикация",
        max_length=3000,
        widget=forms.Textarea(attrs={
            "rows": 4,
            "placeholder": "Задай вопрос по теме или поделись примером...",
        }),
    )
    image = forms.FileField(
        label="Картинка (необязательно)",
        required=False,
        widget=forms.ClearableFileInput(attrs={
            "accept": "image/jpeg,image/png,image/webp",
        }),
    )

    def clean_image(self):
        upload = self.cleaned_data.get("image")
        if not upload:
            return None

        if upload.size > 3 * 1024 * 1024:
            raise forms.ValidationError("Картинка должна весить не больше 3 МБ.")

        try:
            with Image.open(upload, formats=("JPEG", "PNG", "WEBP")) as source:
                if source.width * source.height > 12_000_000:
                    raise forms.ValidationError("Слишком большое разрешение картинки.")

                picture = ImageOps.exif_transpose(source)
                picture.thumbnail((1200, 1200))
                output = BytesIO()
                picture.convert("RGB").save(output, format="JPEG", quality=82)
                return output.getvalue()

        except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError):
            raise forms.ValidationError(
                "Не удалось прочитать картинку. Загрузи JPEG, PNG или WebP."
            ) from None


class ReplyForm(forms.Form):
    text = forms.CharField(
        label="Твой ответ",
        max_length=1500,
        widget=forms.Textarea(attrs={
            "rows": 3,
            "placeholder": "Объясни, как ты бы решил задачу...",
        }),
    )
