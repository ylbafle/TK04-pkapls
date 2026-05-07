from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Q  
from django.shortcuts import get_object_or_404
from ..models import Pesanan
from ..serializers import DriverUpdateSerializer
from rest_framework.renderers import TemplateHTMLRenderer, JSONRenderer
from django.shortcuts import redirect
from ride.models import Rating

# TC-BA-04: Memastikan akses hanya oleh pengemudi
class IsDriver(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        return request.user.role == 'pengemudi'
    
# TC-CSRF-02 & TC-CSRF-03: APIView dan TemplateHTMLRenderer membuat Django otomatis melakukan verifikasi token CSRF pada setiap request POST
# Jika token salah atau tidak ada, sistem akan memberikan respon 403 Forbidden
class AntreanPesananView(APIView):
    permission_classes = [IsDriver]
    renderer_classes = [TemplateHTMLRenderer, JSONRenderer]
    template_name = 'ride/pesanan_pengemudi.html'

    def get(self, request):
        from django.db.models import Q
        pesanan = Pesanan.objects.filter(
            Q(status='menunggu') | Q(status='diambil', pengemudi=request.user)
        ).order_by('waktu_pesan')
        
        # Hardcoded layanan data
        layanan_list = [
            {'id': 'normalJek', 'nama': 'NormalJek', 'tarif': 20000},
            {'id': 'hematJek', 'nama': 'HematJek', 'tarif': 5000},
            {'id': 'premiumJek', 'nama': 'PremiumJek', 'tarif': 100000},
        ]
        
        return Response({'pesanan': pesanan, 'layanan_list': layanan_list})

class UpdateStatusPesananView(APIView):
    permission_classes = [IsDriver]

    def patch(self, request, pk):
        pesanan = get_object_or_404(Pesanan, pk=pk)
        
        if pesanan.status == 'diambil' and pesanan.pengemudi != request.user:
            return Response(
                {"error": "Anda tidak memiliki otoritas atas pesanan ini."}, 
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = DriverUpdateSerializer(pesanan, data=request.data, partial=True)
        
        if serializer.is_valid():
            if serializer.validated_data.get('status') == 'diambil':
                serializer.save(pengemudi=request.user)
            else:
                serializer.save()
            return redirect('pengemudi-pesanan')
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # Method POST untuk handle form HTML (karena HTML Form tidak support PATCH secara native)
    def post(self, request, pk):
        pesanan = get_object_or_404(Pesanan, pk=pk)
        new_status = request.data.get('status')

        # Mencegah Insecure Direct Object Reference dengan
        # memastikan hanya pengemudi yang mengambil yang bisa menyelesaikan order
        if pesanan.status == 'diambil' and pesanan.pengemudi != request.user:
            return Response({"error": "Ini bukan pesananmu!"}, status=status.HTTP_403_FORBIDDEN)

        # Update status
        pesanan.status = new_status
        
        # Kalau statusnya diambil, catat pengemudinya
        if new_status == 'diambil':
            pesanan.pengemudi = request.user
            
        pesanan.save()
        
        return redirect('pengemudi-pesanan')

class DriverRatingView(APIView):
    permission_classes = [IsDriver]
    renderer_classes = [TemplateHTMLRenderer]
    template_name = 'ride/rating_pengemudi.html'

    def get(self, request):
        ratings = Rating.objects.filter(
            pesanan__pengemudi=request.user
        ).select_related('pesanan').order_by('-pesanan__waktu_pesan')

        return Response({
            'ratings': ratings
        })
    
@login_required(login_url='login')
def riwayat_pengemudi(request):
    query = request.GET.get('q', '')
    # Filter berdasarkan pengemudi, bukan penumpang
    pesanan_list = Pesanan.objects.filter(
        pengemudi=request.user,
        status__in=['selesai', 'batal']
    ).order_by('-waktu_pesan')

    if query:
        pesanan_list = pesanan_list.filter(
            Q(titik_jemput__icontains=query) |
            Q(titik_tujuan__icontains=query)
        )

    return render(request, 'ride/riwayat_pengemudi.html', {
        'pesanan_list': pesanan_list,
        'query': query,
    })