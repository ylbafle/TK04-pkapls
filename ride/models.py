# ride/models.py

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


# Layanan didefinisikan sebagai hardcoded choices
LAYANAN_CHOICES = (
    ('normalJek', 'NormalJek'),
    ('hematJek', 'HematJek'),
    ('premiumJek', 'PremiumJek'),
)

LAYANAN_TARIF = {
    'normalJek': 20000,
    'hematJek': 5000,
    'premiumJek': 100000,
}


class Pesanan(models.Model):
    STATUS_CHOICES = (
        ('menunggu', 'Menunggu Pengemudi'),
        ('diambil', 'Sedang Perjalanan'),
        ('selesai', 'Selesai'),
        ('batal', 'Dibatalkan'),
    )
    penumpang = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pesanan_penumpang')
    pengemudi = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='pesanan_pengemudi')
    layanan = models.CharField(max_length=20, choices=LAYANAN_CHOICES, default='normalJek')

    # TC-CI-04g: Karakter berbahaya seperti <script> akan disimpan sebagai string literal
    # Saat dirender di template Django menggunakan {{ }}, karakter akan otomatis di-escape (hal ini sebagai XSS Protection)
    titik_jemput = models.CharField(max_length=255)
    titik_tujuan = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='menunggu')
    waktu_pesan = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Pesanan {self.id} - ke {self.titik_tujuan}"


class Rating(models.Model):
    # OneToOne ke Pesanan — satu pesanan hanya bisa dirating sekali
    pesanan = models.OneToOneField(
        Pesanan,
        on_delete=models.CASCADE,
        related_name='rating'
    )
 
    penumpang = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ratings_diberikan'
    )

    bintang = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
  
    komentar = models.TextField(blank=True, max_length=500)
    waktu_rating = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-waktu_rating']

    def __str__(self):
        return f"Rating {self.bintang}★ untuk pesanan #{self.pesanan.id} oleh {self.penumpang.username}"