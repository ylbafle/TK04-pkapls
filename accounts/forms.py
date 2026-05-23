# accounts/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        # Tentukan field apa saja yang boleh diisi saat register
        fields = ('username', 'nomor_telepon', 'role')


class CustomUserUpdateForm(forms.ModelForm):
    nomor_telepon = forms.CharField(required=False, max_length=15)
    role = forms.ChoiceField(
        choices=(
            ('penumpang', 'Penumpang'),
            ('pengemudi', 'Pengemudi'),
        ),
        required=True,
    )
    is_active = forms.BooleanField(required=False, label='Akun aktif')

    class Meta:
        model = CustomUser
        fields = ('username', 'nomor_telepon', 'role', 'is_active')

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if not username:
            raise forms.ValidationError('Username tidak boleh kosong.')
        return username

    def clean_nomor_telepon(self):
        nomor = self.cleaned_data.get('nomor_telepon', '')
        nomor = nomor.strip()
        if nomor and not nomor.isdigit():
            raise forms.ValidationError('Nomor telepon hanya boleh berisi angka.')
        return nomor