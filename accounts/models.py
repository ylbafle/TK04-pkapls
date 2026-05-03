from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('penumpang', 'Penumpang'),
        ('pengemudi', 'Pengemudi'),
        ('penyedia', 'Penyedia Layanan'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='penumpang')
    nomor_telepon = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"