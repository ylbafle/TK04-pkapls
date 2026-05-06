# ride/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Q
from .models import Pesanan

@login_required(login_url='login')
def riwayat_pesanan(request):
    # Hanya pesanan milik penumpang yang sedang login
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