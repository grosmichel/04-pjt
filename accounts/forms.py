from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth import get_user_model

PROFILE_FIELDS = (
    'username', 'email', 'last_name', 'first_name', 'gender', 'age',
    'weekly_reading_hours', 'annual_reading_count', 'favorite_genre',
)


class ProfileFormStyleMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = (
                'form-select' if isinstance(field.widget, forms.Select) else 'form-control'
            )


class CstmCreate(ProfileFormStyleMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = PROFILE_FIELDS

class CstmChange(ProfileFormStyleMixin, UserChangeForm):
    password = None

    class Meta(UserChangeForm.Meta):
        model = get_user_model()
        fields = PROFILE_FIELDS

