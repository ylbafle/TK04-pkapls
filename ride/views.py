# ride/views.py — file lengkap dengan fitur rating ditambahkan

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q

from .models import Pesanan, Rating
from .forms import RatingForm

@login_required(login_url='login')
def riwayat_pesanan(request):
    # Hanya pesanan milik penumpang yang sedang login (Least Privilege)
    pesanan_list = Pesanan.objects.filter(penumpang=request.user).order_by('-waktu_pesan')

    # Fitur pencarian (aman dari SQL Injection karena ORM)
    query = request.GET.get('q')
    if query:
        pesanan_list = pesanan_list.filter(
            Q(titik_jemput__icontains=query) |
            Q(titik_tujuan__icontains=query)
        )

    context = {
        'pesanan_list': pesanan_list,
        'query': query,
    }
    return render(request, 'ride/riwayat.html', context)


# ─── View baru: Rating ────────────────────────────────────────────────────────

@login_required(login_url='login')
def beri_rating(request, pesanan_id):
    pesanan = get_object_or_404(
        Pesanan,
        id=pesanan_id,
        penumpang=request.user,    
        status='selesai'          
    )

    if hasattr(pesanan, 'rating'):
        messages.info(request, 'Pesanan ini sudah pernah kamu beri rating.')
        return redirect('riwayat_pesanan')

    if request.method == 'POST':
        form = RatingForm(request.POST)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.pesanan = pesanan
            rating.penumpang = request.user  # Selalu ambil dari session, bukan dari input
            rating.save()
            messages.success(request, 'Rating berhasil dikirim! Terima kasih atas ulasanmu.')
            return redirect('riwayat_pesanan')
    else:
        form = RatingForm()

    context = {
        'form': form,
        'pesanan': pesanan,
    }
    return render(request, 'ride/beri_rating.html', context)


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