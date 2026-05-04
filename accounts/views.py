from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required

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
    return render(request, 'accounts/dashboard.html', {'user': request.user})

def logout_view(request):
    # security 2 (broken auth): hancurin session tokennya aupaya beneran expired abis dia logout
    logout(request)
    return redirect('login')