from django.urls import path
from . import views

urlpatterns = [
    path('riwayat/', views.riwayat_pesanan, name='riwayat'),
    path('rating/<int:pesanan_id>/', views.beri_rating, name='beri_rating'),
    path('rating/<int:pesanan_id>/detail/', views.detail_rating, name='detail_rating'),
]