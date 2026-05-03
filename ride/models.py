from django.db import models
from django.conf import settings

class Layanan(models.Model):
    nama_layanan = models.CharField(max_length=50)
    tarif_dasar = models.IntegerField(help_text="Tarif dasar per perjalanan")
    
    def __str__(self):
        return self.nama_layanan

class Pesanan(models.Model):
    STATUS_CHOICES = (
        ('menunggu', 'Menunggu Pengemudi'),
        ('diambil', 'Sedang Perjalanan'),
        ('selesai', 'Selesai'),
        ('batal', 'Dibatalkan'),
    )
    # panggil model user yang sudah dipisah menggunakan settings
    penumpang = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pesanan_penumpang')
    pengemudi = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='pesanan_pengemudi')
    layanan = models.ForeignKey(Layanan, on_delete=models.CASCADE)
    
    titik_jemput = models.CharField(max_length=255)
    titik_tujuan = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='menunggu')
    waktu_pesan = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Pesanan {self.id} - ke {self.titik_tujuan}"

class Ulasan(models.Model):
    pesanan = models.OneToOneField(Pesanan, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    komentar = models.TextField(blank=True, null=True)
    waktu_ulasan = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Ulasan Pesanan {self.pesanan.id} - Bintang {self.rating}"