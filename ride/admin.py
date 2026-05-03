from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Layanan, Pesanan, Ulasan

admin.site.register(Layanan)
admin.site.register(Pesanan)
admin.site.register(Ulasan)