from django.urls import path
from .views.views_penumpang import BatalkanPesananView, PesananListCreateView
from .views.views_pengemudi import AntreanPesananView, UpdateStatusPesananView

urlpatterns = [
    path('penumpang/pesanan/', PesananListCreateView.as_view(), name='penumpang-pesanan'),
    path('pengemudi/pesanan/', AntreanPesananView.as_view(), name='pengemudi-pesanan'),
    path('penumpang/pesanan/<int:pk>/batal/', BatalkanPesananView.as_view(), name='batal-pesanan'),
    path('pengemudi/pesanan/<int:pk>/', UpdateStatusPesananView.as_view(), name='pengemudi-update'),
]