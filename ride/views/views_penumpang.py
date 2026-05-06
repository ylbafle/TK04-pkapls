from pyexpat.errors import messages

from django.shortcuts import get_object_or_404, render, redirect
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.renderers import TemplateHTMLRenderer, JSONRenderer

from ride.forms import RatingForm
from ..models import Pesanan
from ..serializers import PesananSerializer

from ride.models import Pesanan, Rating, LAYANAN_TARIF
from django.contrib.auth.decorators import login_required
from django.db.models import Q

class IsPenumpang(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        return request.user.role == 'penumpang'

class PesananListCreateView(APIView):
    permission_classes = [IsPenumpang]
    renderer_classes = [TemplateHTMLRenderer, JSONRenderer]
    template_name = 'ride/pesanan_penumpang.html'

    # Kita buat fungsi pembantu agar layanan_list selalu tersedia (hardcoded)
    def get_layanan_data(self):
        return [
            {'id': 'normalJek', 'nama': 'NormalJek', 'tarif': 20000},
            {'id': 'hematJek', 'nama': 'HematJek', 'tarif': 5000},
            {'id': 'premiumJek', 'nama': 'PremiumJek', 'tarif': 100000},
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
        
        pesanan = Pesanan.objects.filter(penumpang=request.user).order_by('-waktu_pesan')
        return Response({
            'pesanan': PesananSerializer(pesanan, many=True).data,
            'layanan_list': self.get_layanan_data(),
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
class BatalkanPesananView(APIView):
    permission_classes = [IsPenumpang]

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

# FITUR RIWAYAT (Halaman List Pesanan yang sudah selesai)
@login_required(login_url='login')
def riwayat_pesanan(request):
    # Penumpang hanya melihat pesanan miliknya sendiri
    pesanan_list = Pesanan.objects.filter(penumpang=request.user).order_by('-waktu_pesan')

    query = request.GET.get('q')
    if query:
        pesanan_list = pesanan_list.filter(
            Q(titik_jemput__icontains=query) |
            Q(titik_tujuan__icontains=query)
        )

    return render(request, 'ride/riwayat.html', {'pesanan_list': pesanan_list, 'query': query})

# FITUR MEMBERI RATING (Khusus Penumpang)
@login_required(login_url='login')
def beri_rating(request, pesanan_id):
    # Security: Pastikan pesanan itu miliknya DAN statusnya sudah 'selesai'
    pesanan = get_object_or_404(Pesanan, id=pesanan_id, penumpang=request.user, status='selesai')

    # Cek apakah sudah ada ulasan (mencegah double ulasan)
    if hasattr(pesanan, 'ulasan'): 
        messages.info(request, 'Pesanan ini sudah pernah kamu beri rating.')
        return redirect('riwayat_pesanan')

    if request.method == 'POST':
        # Sesuaikan dengan nama Form yang dibuat temanmu
        form = RatingForm(request.POST) 
        if form.is_valid():
            ulasan = form.save(commit=False)
            ulasan.pesanan = pesanan
            ulasan.save()
            messages.success(request, 'Rating berhasil dikirim!')
            return redirect('riwayat_pesanan')
    else:
        form = RatingForm()

    return render(request, 'ride/rating.html', {'form': form, 'pesanan': pesanan})

@login_required(login_url='login')
def detail_rating(request, pesanan_id):
    """
    View untuk melihat detail rating yang sudah diberikan pada suatu pesanan.
    Read-only, tidak ada form POST.
    """

    pesanan = get_object_or_404(
        Pesanan,
        id=pesanan_id,
        penumpang=request.user
    )

    rating = getattr(pesanan, 'rating', None)
    if not rating:
        messages.warning(request, 'Pesanan ini belum memiliki rating.')
        return redirect('beri_rating', pesanan_id=pesanan_id)

    context = {
        'pesanan': pesanan,
        'rating': rating,
    }
    return render(request, 'ride/detail_rating.html', context)
