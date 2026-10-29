from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth import get_user_model

class CstmCreate(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = get_user_model()

class CstmChange(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = get_user_model()

