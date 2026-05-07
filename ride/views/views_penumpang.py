from django.contrib import messages
from django.shortcuts import get_object_or_404, render, redirect
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.renderers import TemplateHTMLRenderer, JSONRenderer
from ride.forms import RatingForm
from ..models import Pesanan
from ..serializers import PesananSerializer

from ride.models import Pesanan, Rating, LAYANAN_TARIF
from ride.models import Pesanan, Rating
from ride.serializers import PesananSerializer
from django.contrib.auth.decorators import login_required
from django.db.models import Q

# TC-BA-04: Memastikan akses hanya oleh penumpang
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
        # TC-SQLi-04g: Mencegah kebocoran data riwayat user lain (SQL Injection & Authorization)
        # Menggunakan Django ORM filter() untuk otomatis mencegah SQLi dan mengunci data milik user yang login
        pesanan = Pesanan.objects.filter(penumpang=request.user).order_by('-waktu_pesan')
        serializer = PesananSerializer(pesanan, many=True)
        return Response({
            'pesanan': serializer.data,
            'layanan_list': self.get_layanan_data(),
        })

    def post(self, request):
        # TC-CSRF-04g: Endpoint dilindungi oleh Middleware CSRF Django
        # Request POST tanpa token CSRF yang valid dari form pemesanan akan ditolak (akan menampilkan 403 Forbidden)
        serializer = PesananSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(penumpang=request.user)
            return redirect('penumpang-pesanan')

        pesanan = Pesanan.objects.filter(penumpang=request.user).order_by('-waktu_pesan')
        return Response({
            'pesanan': PesananSerializer(pesanan, many=True).data,
            'layanan_list': self.get_layanan_data(),
            'errors': serializer.errors,
        }, status=status.HTTP_400_BAD_REQUEST)


class BatalkanPesananView(APIView):
    permission_classes = [IsPenumpang]

    def post(self, request, pk):
        # Security (CWE-285): pastikan pesanan milik user yang login
        pesanan = get_object_or_404(Pesanan, pk=pk, penumpang=request.user)

        if pesanan.status == 'menunggu':
            pesanan.status = 'batal'
            pesanan.save()
            return redirect('penumpang-pesanan')
        else:
            return Response(
                {"error": "Pesanan tidak dapat dibatalkan karena sudah diproses."},
                status=status.HTTP_400_BAD_REQUEST,
            )


# ─── RIWAYAT ────────────────────────────────────────────────────────────────

@login_required(login_url='login')
def riwayat_pesanan(request):
    pesanan_list = Pesanan.objects.filter(penumpang=request.user).order_by('-waktu_pesan')

    query = request.GET.get('q')
    if query:
        pesanan_list = pesanan_list.filter(
            Q(titik_jemput__icontains=query) |
            Q(titik_tujuan__icontains=query)
        )

    return render(request, 'ride/riwayat.html', {'pesanan_list': pesanan_list, 'query': query})


# ─── BERI RATING ────────────────────────────────────────────────────────────

@login_required(login_url='login')
def beri_rating(request, pesanan_id):
    # Security: hanya pesanan milik user ini yang statusnya 'selesai'
    pesanan = get_object_or_404(
        Pesanan, id=pesanan_id, penumpang=request.user, status='selesai'
    )

    # ✅ FIX: hasattr() selalu True karena Django bikin descriptor otomatis.
    #         Pakai getattr + try/except untuk cek apakah rating benar-benar ada.
    try:
        _ = pesanan.rating  # akan raise Rating.DoesNotExist jika belum ada
        messages.info(request, 'Pesanan ini sudah pernah kamu beri rating.')
        return redirect('riwayat')
    except Rating.DoesNotExist:
        pass  # belum ada rating → lanjut ke form

    if request.method == 'POST':
        form = RatingForm(request.POST)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.pesanan = pesanan
            # ✅ FIX: hanya set rating.penumpang jika field ini memang ada di model Rating.
            #         Kalau model Rating tidak punya field penumpang, hapus baris di bawah.
            #         Penumpang tetap bisa diakses via rating.pesanan.penumpang.
            if hasattr(Rating, 'penumpang'):
                rating.penumpang = request.user
            rating.save()
            messages.success(request, 'Rating berhasil dikirim!')
            return redirect('riwayat')
        # form tidak valid → tampilkan ulang dengan error
    else:
        form = RatingForm()

    return render(request, 'ride/rating.html', {'form': form, 'pesanan': pesanan})


# ─── DETAIL RATING ──────────────────────────────────────────────────────────

@login_required(login_url='login')
def detail_rating(request, pesanan_id):
    """
    View read-only untuk melihat detail rating yang sudah diberikan.
    """
    pesanan = get_object_or_404(Pesanan, id=pesanan_id, penumpang=request.user)

    # ✅ FIX: sama seperti di atas, pakai try/except bukan getattr
    try:
        rating = pesanan.rating
    except Rating.DoesNotExist:
        rating = None

    if not rating:
        messages.warning(request, 'Pesanan ini belum memiliki rating.')
        return redirect('beri_rating', pesanan_id=pesanan_id)

    return render(request, 'ride/detail_rating.html', {
        'pesanan': pesanan,
        'rating': rating,
    })