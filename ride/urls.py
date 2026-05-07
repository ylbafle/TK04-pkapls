from django.urls import path
from . import views
from .views.views_penumpang import BatalkanPesananView, PesananListCreateView
from .views.views_pengemudi import AntreanPesananView, UpdateStatusPesananView, DriverRatingView

urlpatterns = [
    path('penumpang/pesanan/', PesananListCreateView.as_view(), name='penumpang-pesanan'),
    path('pengemudi/pesanan/', AntreanPesananView.as_view(), name='pengemudi-pesanan'),
    path('penumpang/pesanan/<int:pk>/batal/', BatalkanPesananView.as_view(), name='batal-pesanan'),
    path('pengemudi/pesanan/<int:pk>/', UpdateStatusPesananView.as_view(), name='pengemudi-update'),

    path('riwayat/', views.riwayat_pesanan, name='riwayat'),
    path('rating/<int:pesanan_id>/', views.beri_rating, name='beri_rating'),
    path('rating/<int:pesanan_id>/detail/', views.detail_rating, name='detail_rating'),
    path('pengemudi/rating/', DriverRatingView.as_view(), name='pengemudi-rating'),
    path('pengemudi/riwayat/', views.riwayat_pengemudi, name='riwayat-pengemudi'),
]