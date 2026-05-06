from django.shortcuts import get_object_or_404, render, redirect
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.renderers import TemplateHTMLRenderer, JSONRenderer
from ..models import Pesanan
from ..serializers import PesananSerializer

class PesananListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    renderer_classes = [TemplateHTMLRenderer, JSONRenderer]
    template_name = 'ride/pesanan_penumpang.html'

    # Kita buat fungsi pembantu agar layanan_list selalu tersedia
    def get_layanan_data(self):
        return [
            {'id': 1, 'nama': 'NormalJek', 'tarif': 20000},
            {'id': 2, 'nama': 'HematJek', 'tarif': 5000},
            {'id': 3, 'nama': 'PremiumJek', 'tarif': 100000},
        ]

    def get(self, request):
        pesanan = Pesanan.objects.filter(penumpang=request.user).order_by('-waktu_pesan')
        serializer = PesananSerializer(pesanan, many=True)
        
        return Response({
            'pesanan': serializer.data,
            'layanan_list': self.get_layanan_data(),
        })

    def post(self, request):
        serializer = PesananSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(penumpang=request.user)
            return redirect('penumpang-pesanan') # Sesuaikan dengan nama URL di urls.py kamu
        
        # --- PERBAIKAN DI SINI ---
        pesanan = Pesanan.objects.filter(penumpang=request.user).order_by('-waktu_pesan')
        return Response({
            'pesanan': PesananSerializer(pesanan, many=True).data,
            'layanan_list': self.get_layanan_data(),
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
class BatalkanPesananView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        # Cari pesanan, pastikan itu milik user yang sedang login (CWE-285)
        pesanan = get_object_or_404(Pesanan, pk=pk, penumpang=request.user)
        
        # Bisnis Logik: Hanya bisa batal jika belum diambil pengemudi
        if pesanan.status == 'menunggu':
            pesanan.status = 'batal'
            pesanan.save()
            return redirect('penumpang-pesanan')
        else:
            # Jika sudah diambil/selesai, tidak bisa asal batal
            return Response(
                {"error": "Pesanan tidak dapat dibatalkan karena sudah diproses."},
                status=status.HTTP_400_BAD_REQUEST
            )