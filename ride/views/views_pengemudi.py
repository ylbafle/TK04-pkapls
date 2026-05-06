from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.shortcuts import get_object_or_404
from ..models import Pesanan
from ..serializers import DriverUpdateSerializer

# Custom Permission untuk memastikan hanya Driver yang bisa akses
class IsDriver(permissions.BasePermission):
    def has_permission(self, request, view):
        # Asumsi: model User kamu punya field 'is_driver' atau pengecekan serupa
        return request.user.is_authenticated and getattr(request.user, 'is_driver', False)

class AntreanPesananView(APIView):
    """
    Driver melihat daftar pesanan yang statusnya masih 'menunggu'
    """
    permission_classes = [IsDriver] # Proteksi TC-BA-04 (Role-Based)

    def get(self, request):
        # Proteksi TC-SQLi-03: Filter otomatis menggunakan ORM
        pesanan = Pesanan.objects.filter(status='menunggu').order_by('waktu_pesan')
        # Kita pakai PesananSerializer (bukan DriverUpdate) untuk melihat detail
        from ..serializers import PesananSerializer
        serializer = PesananSerializer(pesanan, many=True)
        return Response(serializer.data)

class UpdateStatusPesananView(APIView):
    """
    Driver menerima (Accept) atau menyelesaikan (Selesai) pesanan
    """
    permission_classes = [IsDriver]

    def patch(self, request, pk):
        # Cari pesanan, pastikan ada
        pesanan = get_object_or_404(Pesanan, pk=pk)
        
        # Keamanan Tambahan: Jika status sudah 'diambil', 
        # pastikan hanya driver yang bersangkutan yang bisa mengubahnya
        if pesanan.status == 'diambil' and pesanan.pengemudi != request.user:
            return Response(
                {"error": "Anda tidak memiliki otoritas atas pesanan ini."}, 
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = DriverUpdateSerializer(pesanan, data=request.data, partial=True)
        
        if serializer.is_valid():
            # Jika driver menerima pesanan (status: diambil)
            # Otomatis catat siapa pengemudinya di server (Bukan dari input User)
            if serializer.validated_data.get('status') == 'diambil':
                serializer.save(pengemudi=request.user)
            else:
                serializer.save()
                
            return Response(serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)