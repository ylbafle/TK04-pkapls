from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from .forms import CustomUserCreationForm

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
        return redirect('/admin/')

    if request.method == 'POST':
        # security 1 (code injection): input login divalidasi aman pake authenticationform
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            
            # security 4 (sql injection): cari data usernya pake fungsi bawaan orm django
            user = authenticate(username=username, password=password)
            if user is not None:
                # security 2 (broken auth): bikinin session token baru yg aman buat si user
                login(request, user)
                return redirect('/admin/')
        else:
            # library django-axes di belakang layar catet gagal login ini buat kunci akun kalo udah 5x gagal
            messages.error(request, 'username atau password salah.')
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    # security 2 (broken auth): hancurin session tokennya aupaya beneran expired abis dia logout
    logout(request)
    return redirect('login')