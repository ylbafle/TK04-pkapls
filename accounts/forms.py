# accounts/forms.py
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        # Tentukan field apa saja yang boleh diisi saat register
        fields = ('username', 'nomor_telepon', 'role')