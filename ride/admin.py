from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Pesanan, Rating

admin.site.register(Pesanan)
admin.site.register(Rating)