# ride/forms.py — tambahkan RatingForm di sini

from django import forms
from .models import Rating


class RatingForm(forms.ModelForm):
    """
    Form untuk input rating & ulasan penumpang.

    Keamanan:
    - Menggunakan ModelForm (bukan raw input) → validasi otomatis
    - Field bintang dibatasi pilihan 1-5 (tidak bisa dimanipulasi)
    - Komentar dibatasi max 500 karakter
    - Django auto-escape saat ditampilkan di template dengan {{ }}
    - CSRF token ditangani di template dengan {% csrf_token %}
    """

    # Override field bintang supaya muncul sebagai pilihan radio/select yang jelas
    bintang = forms.ChoiceField(
        choices=[
            (5, '⭐⭐⭐⭐⭐ — Sangat Puas'),
            (4, '⭐⭐⭐⭐ — Puas'),
            (3, '⭐⭐⭐ — Cukup'),
            (2, '⭐⭐ — Kurang Puas'),
            (1, '⭐ — Tidak Puas'),
        ],
        widget=forms.RadioSelect,
        label='Nilai Rating',
    )

    komentar = forms.CharField(
        required=False,
        max_length=500,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Ceritakan pengalamanmu (opsional)...',
            'class': 'komentar-input',
        }),
        label='Komentar',
    )

    class Meta:
        model = Rating
        fields = ['bintang', 'komentar']