from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.http import HttpResponseForbidden
from django.db.models import Q
from functools import wraps

from .forms import CustomUserCreationForm, CustomUserUpdateForm
from .models import CustomUser
from ride.models import Pesanan, Rating

def register_view(request):
    if request.user.is_authenticated:
        return redirect('/admin/') 

    if request.method == 'POST':
        # security 1 (code injection): aman bro, form bawaan django udah ngurusin validasi n sanitasi inputnya
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            # security 2 (broken auth): password langsung otomatis di-hash pake pbkdf2
            # security 4 (sql injection): form.save() murni pake orm, ga ada query sql 
            user = form.save()
            messages.success(request, 'akun berhasil dibuat! silakan login.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard') # ubah dari /admin/ ke dashboard

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard') # ubah juga yang di sini ya
        else:
            messages.error(request, 'username atau password salah.')
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})

@login_required(login_url='login')
def dashboard_view(request):
    # kita lempar data user ke html biar bisa dicek rolenya
    context = {'user': request.user}
    
    # Jika penyedia, tambahkan statistik untuk admin dashboard
    if request.user.role == 'penyedia':
        context.update({
            'total_penumpang': CustomUser.objects.filter(role='penumpang').count(),
            'total_pengemudi': CustomUser.objects.filter(role='pengemudi').count(),
            'active_drivers': CustomUser.objects.filter(role='pengemudi', is_active=True).count(),
            'total_pesanan': Pesanan.objects.count(),
            'total_rating': Rating.objects.count(),
        })
    
    return render(request, 'accounts/dashboard.html', context)
def penyedia_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if request.user.role != 'penyedia':
            return HttpResponseForbidden('Akses terbatas untuk Penyedia Layanan.')
        return view_func(request, *args, **kwargs)
    return wrapper


@penyedia_required
def penyedia_redirect(request):
    """Redirect ke dashboard yang sekarang sudah unified"""
    return redirect('dashboard')


@penyedia_required
def penyedia_users(request):
    query = request.GET.get('q', '')
    users = CustomUser.objects.filter(role__in=['penumpang', 'pengemudi']).order_by('role', 'username')
    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(nomor_telepon__icontains=query)
        )

    return render(request, 'accounts/penyedia_users.html', {
        'users': users,
        'query': query,
    })


@penyedia_required
def penyedia_edit_user(request, user_id):
    user_obj = get_object_or_404(CustomUser, id=user_id, role__in=['penumpang', 'pengemudi'])

    if request.method == 'POST':
        form = CustomUserUpdateForm(request.POST, instance=user_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Data pengguna berhasil diperbarui.')
            return redirect('penyedia-users')
    else:
        form = CustomUserUpdateForm(instance=user_obj)

    return render(request, 'accounts/penyedia_user_edit.html', {
        'form': form,
        'user_obj': user_obj,
    })


@penyedia_required
def penyedia_orders(request):
    query = request.GET.get('q', '')
    pesanan_list = Pesanan.objects.select_related('penumpang', 'pengemudi').order_by('-waktu_pesan')

    if query:
        pesanan_list = pesanan_list.filter(
            Q(titik_jemput__icontains=query) |
            Q(titik_tujuan__icontains=query) |
            Q(status__icontains=query) |
            Q(penumpang__username__icontains=query)
        )

    return render(request, 'accounts/penyedia_orders.html', {
        'pesanan_list': pesanan_list,
        'query': query,
    })


@penyedia_required
def penyedia_ratings(request):
    query = request.GET.get('q', '')
    ratings = Rating.objects.select_related('pesanan', 'penumpang').order_by('-waktu_rating')

    if query:
        ratings = ratings.filter(
            Q(komentar__icontains=query) |
            Q(pesanan__titik_jemput__icontains=query) |
            Q(penumpang__username__icontains=query)
        )

    return render(request, 'accounts/penyedia_ratings.html', {
        'ratings': ratings,
        'query': query,
    })

def logout_view(request):
    # security 2 (broken auth): hancurin session tokennya aupaya beneran expired abis dia logout
    logout(request)
    return redirect('login')