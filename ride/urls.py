from django.urls import path
from . import views

urlpatterns = [
    path('riwayat/', views.riwayat_pesanan, name='riwayat'),
]