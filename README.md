# TK3-Pkapls

LINK DEMO YT :  
https://www.youtube.com/watch?v=7OAgvis8zeo

---

# Deskripsi Aplikasi

CyberJek adalah sebuah platform yang menghubungkan penumpang yang membutuhkan tumpangan dengan pengemudi ojek di sekitar mereka hanya dalam beberapa ketukan di layar smartphone.

Melalui CyberJek, penumpang dapat dengan praktis memesan perjalanan, melihat kembali riwayat rute yang pernah ditempuh, hingga memberikan rating sebagai bentuk apresiasi atas pelayanan pengemudi. Di sisi lain, aplikasi ini juga membekali para pengemudi dengan sistem yang mudah dipahami untuk mencari pesanan terdekat dan memantau performa harian mereka. Dengan antarmuka yang bersih dan mudah digunakan, CyberJek memastikan setiap pengguna, baik yang diantar maupun yang mengantar, mendapatkan pengalaman perjalanan yang lancar dan nyaman dari titik jemput hingga ke tempat tujuan.

---

## Penjelasan Singkat Skenario

CyberJek adalah implementasi dari skenario **Ride-Hailing Platform**. Aplikasi ini menghubungkan tiga peran utama:

### Penumpang
- Dapat memesan ojek (memasukkan titik jemput dan tujuan)
- Melihat riwayat perjalanan yang sudah dilakukan
- Memberikan rating dan ulasan kepada pengemudi setelah perjalanan selesai

### Pengemudi
- Dapat melihat daftar pesanan yang tersedia (menunggu)
- Mengambil pesanan
- Mengubah status pesanan (diambil, selesai, batal)
- Melihat riwayat pekerjaan yang pernah diselesaikan beserta rating yang diterima

### Penyedia Layanan (Admin)
- Bertindak sebagai pengelola platform yang dapat mengakses admin Django untuk mengelola master data (layanan, pengguna, pesanan, ulasan) serta memantau aktivitas transaksi

Seluruh fitur dibangun dengan menerapkan prinsip secure coding sesuai dengan empat area mitigasi yang diminta:
- SQL Injection Prevention
- Code Injection (XSS) Prevention
- Broken Authentication Mitigation
- CSRF Protection

Aplikasi menggunakan Django sebagai backend, SQLite sebagai database, serta template bawaan Django dengan auto-escaping untuk menampilkan data.

---

# Fitur yang Diimplementasikan

Aplikasi CyberJek dirancang untuk memfasilitasi interaksi antara penumpang, pengemudi, dan penyedia layanan secara mulus.

Fitur dasarnya dimulai dari sistem Login dan Register berbasis role yang memungkinkan pengguna masuk ke dashboard sesuai perannya masing-masing. Setelah terautentikasi, pengguna dapat mengakses fitur Pesanan untuk mencari driver atau menerima orderan di sekitar, memantau Riwayat perjalanan yang telah diselesaikan, hingga menggunakan sistem Rating untuk mengevaluasi dan menjaga kualitas layanan antar pengguna.

Dari segi keamanan, aplikasi ini menerapkan beberapa keamanan mengikuti standar OWASP. Modul autentikasi dilindungi secara ketat dari serangan Brute Force melalui mekanisme rate limiting dan account lockout, serta memastikan kerahasiaan data dengan menyimpan password dalam bentuk hash (PBKDF2 SHA256). Pengelolaan session juga dikonfigurasi agar kedaluwarsa secara absolut saat logout, mencegah akses tidak sah ke halaman-halaman terproteksi.

Secara keseluruhan, CyberJek tidak hanya berfokus pada kelengkapan fitur ride-hailing, tetapi juga memprioritaskan integritas dan keamanan sistem. Penggunaan lapisan ORM (Object-Relational Mapping) dari Django membuat aplikasi kebal terhadap ancaman SQL Injection, sementara fitur auto-escaping pada template engine menetralisir risiko XSS dan HTML Injection. Ditambah dengan validasi token CSRF pada setiap transaksi form, aplikasi ini memastikan bahwa setiap pertukaran data berjalan dengan aman dan terverifikasi.

---

# Stack Teknologi

Aplikasi CyberJek dibangun menggunakan backend Django (Python) dengan database SQLite. Untuk frontend digunakan HTML, CSS, dan Django Templates.

Dari sisi security, CyberJek menggunakan:
- Django Middleware sebagai CSRF protection
- PBKDF2 untuk password hashing
- Role-Based Access Control (RBAC) dengan prinsip least privilege pada setiap role

---

# Petunjuk Instalasi Singkat

## How to run CyberJek on your device (laptop)

### Clone Repository

```bash
git clone https://gitlab.cs.ui.ac.id/pkpl26/45-pkapls/tk3-pkapls.git
cd tk3-pkapls
```

### Activate Virtual Environment

#### Windows

```bash
python -m venv env
env\Scripts\activate
```

#### Linux / Mac

```bash
python3 -m venv env
source env/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Migrate Database

```bash
python manage.py makemigrations
python manage.py migrate
```

### Run Server

```bash
python manage.py runserver
```

---

# Implementasi Secure Coding

# SQL Injection

Memitigasi CWE-89 (Improper Neutralization of Special Elements used in an SQL Command) dengan mencegah attacker melewati autentikasi dengan memasukkan payload seperti:

```sql
' OR '1'='1' --
```

pada form login, mencegah ekstraksi data dari tabel lain menggunakan perintah `UNION SELECT` lewat kolom pencarian (search bar), dan enforcement melalui code review untuk memastikan tidak ada raw SQL query yang ditulis menggunakan string concatenation.

## Teknik Mitigasi

- Menggunakan fungsi `authenticate()` yang otomatis memisahkan data input dari perintah SQL di tingkat database driver (parameterized query), sehingga payload SQL dianggap sebagai string biasa dan karakter spesial SQL tidak bisa dieksekusi.
- Penggunaan abstraksi Django ORM (`.filter()`, `__icontains`) yang otomatis membersihkan (sanitize) input pengguna sehingga `UNION SELECT` hanya dianggap sebagai kata pencarian literal, bukan eksekusi query.
- Mematuhi best practice keamanan dengan memanfaatkan built-in form handling (`form.save()`) dan model manager untuk semua interaksi CRUD database, menghindari penggunaan `django.db.connection.cursor` secara manual.

---

## Code Snippet

### TC-SQLi-01: Login Bypass via SQL Injection

#### Login

##### Snippet before

```python
# menggunakan string concatenation langsung ke query
query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
cursor.execute(query)
```

##### Snippet after

```python
# pakai fungsi bawaan Django yang mengimplementasikan parameterized query
User = authenticate(request, username=username, password=password)
```

---

### TC-SQLi-02: Data Extraction via Search Input

#### Login

##### Snippet before

```python
# menggunakan string concatenation langsung ke query
query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
cursor.execute(query)
```

##### Snippet after

```python
# pakai fungsi bawaan Django yang implement parameterized query
User = authenticate(request, username=username, password=password)
```

#### Riwayat

##### Snippet before

```python
query = request.GET.get('q', '')

pesanan_list = Pesanan.objects.raw(
    f"SELECT * FROM ride_pesanan WHERE titik_jemput LIKE '%{query}%'"
)
```

##### Snippet after

```python
query = request.GET.get('q')

pesanan_list = Pesanan.objects.filter(
    penumpang=request.user
).order_by('-waktu_pesan')

if query:
    pesanan_list = pesanan_list.filter(
        Q(titik_jemput__icontains=query) |
        Q(titik_tujuan__icontains=query)
    )
```

#### Penyedia layanan

##### Snippet before

```python
# Berbahaya: Input 'q' digabungkan langsung ke string query SQL
query = request.GET.get('q', '')

# Jika input: ' OR 1=1 -- , maka semua data akan bocor
pesanan = Pesanan.objects.raw(
    f"SELECT * FROM ride_pesanan WHERE titik_jemput LIKE '%{query}%'"
)
```

##### Snippet after

```python
query = request.GET.get('q', '')

pesanan_list = Pesanan.objects.select_related(
    'penumpang',
    'pengemudi'
).order_by('-waktu_pesan')

if query:
    # ORM menangani sanitasi input 'query' secara otomatis
    pesanan_list = pesanan_list.filter(
        Q(titik_jemput__icontains=query) |
        Q(penumpang__username__icontains=query)
    )
```

---

### TC-SQLi-03: Parameterized Query Verification (White-box)

#### Register

##### Snippet before

```python
cursor.execute(
    "SELECT * FROM users WHERE id = %s" % user_id
)
```

##### Snippet after

```python
user = form.save()
```

#### Pesanan

##### Snippet before

```python
pesanan = Pesanan.objects.raw(
    f"SELECT * FROM ride_pesanan WHERE penumpang_id = {request.user.id}"
)
```

##### Snippet after

```python
pesanan = Pesanan.objects.filter(
    penumpang=request.user
).order_by('-waktu_pesan')
```

#### Riwayat

##### Snippet before

```python
query = "SELECT * FROM ride_pesanan WHERE penumpang_id = " + str(request.user.id)
cursor.execute(query)
```

##### Snippet after

```python
pesanan_list = Pesanan.objects.filter(
    penumpang=request.user
).order_by('-waktu_pesan')
```

#### Rating

##### Snippet before

```python
query = "SELECT * FROM ride_rating WHERE pesanan__pengemudi='" + str(user_id) + "'"
cursor.execute(query)
```

##### Snippet after

```python
ratings = Rating.objects.filter(
    pesanan__pengemudi=request.user
).select_related('pesanan').order_by('-pesanan__waktu_pesan')
```

#### Penyedia layanan

##### Snippet before

```python
is_active = request.POST.get('is_active') == 'on'

query = f"""
UPDATE accounts_customuser
SET is_active = {is_active}
WHERE id = {user_id}
"""

cursor.execute(query)
```

##### Snippet after

```python
if request.method == 'POST':
    form = CustomUserUpdateForm(
        request.POST,
        instance=user_obj
    )

    if form.is_valid():
        form.save()
```

---

### TC-SQLi-04g: Pencarian Riwayat Perjalanan

##### Snippet before

```python
pesanan_list = Pesanan.objects.all()
```

##### Snippet after

```python
pesanan_list = Pesanan.objects.filter(
    penumpang=request.user
).order_by('-waktu_pesan')
```

---

# Code Injection

Melakukan mitigasi CWE-79 (Improper Neutralization of Input During Web Page Generation) dan CWE-94 (Improper Control of Generation of Code) untuk mencegah stored & reflected XSS dengan menghalangi eksekusi script HTML/JS berbahaya.

## Teknik Mitigasi

- Memanfaatkan fitur Context-Aware Auto-Escaping bawaan sistem template Django
- Menggunakan fungsi `escape()` untuk membersihkan input sebelum disimpan
- Menggunakan form bawaan Django di sisi backend
- Pemisahan antara struktur template dan variabel data di Django

---

## Code Snippet

### TC-CI-01: Script Tag Injection (Stored/Reflected XSS)

#### Dashboard Template

##### Snippet before

```html
<h2>Halo, {{ user.username|safe }}!</h2>
```

##### Snippet after

```html
<h2>Halo, {{ user.username }}! 👋</h2>
```

#### Pesanan

##### Snippet before

```python
return value
```

##### Snippet after

```python
return escape(value)
```

#### Riwayat

##### Snippet before

```html
<div>{{ pesanan.titik_jemput|safe }}</div>
```

##### Snippet after

```html
<div>{{ pesanan.titik_jemput }}</div>
```

#### Rating

##### Snippet before

```html
<div class="komentar-text">{{ rating.komentar|safe }}</div>
```

##### Snippet after

```html
{{ r.komentar|default:"(Tidak ada komentar)" }}
```

---

### TC-CI-02: HTML Injection via Input Field

#### Login and Register

##### Snippet before

```python
def login_vulnerable(request):
    if request.method == 'POST':
        username = request.POST.get('username')

        return HttpResponse(
            f"<div class='error'>Login gagal untuk: {username}</div>"
        )
```

##### Snippet after

```html
{% for field in form %}
<div class="form-group">
    <label for="{{ field.id_for_label }}">
        {{ field.label }}
    </label>

    {{ field }}

    {% if field.errors %}
    <span style="color: #991b1b;">
        {{ field.errors.0 }}
    </span>
    {% endif %}
</div>
{% endfor %}
```

---

### TC-CI-03: Template Injection (SSTI)

#### Login Register and Dashboard

##### Snippet before

```python
template = Template(
    "Halo " + request.POST.get('username')
)

return HttpResponse(
    template.render(Context())
)
```

##### Snippet after

```python
return render(
    request,
    'accounts/dashboard.html',
    {'user': request.user}
)
```

---

### TC-CI-04g: Catatan Pesanan/Review Driver

#### Rating

##### Snippet before

```html
<em>"{{ pesanan.rating.komentar|safe }}"</em>
```

##### Snippet after

```html
<em>"{{ pesanan.rating.komentar }}"</em>
```

---

# Broken Authentication

Dilakukan mitigasi terhadap authentication vulnerability seperti:
- CWE-256
- CWE-916
- CWE-307
- CWE-613
- CWE-306
- CWE-204

## Teknik Mitigasi

- Menggunakan `CustomUserCreationForm`
- Password di-hash menggunakan PBKDF2 SHA256
- Menggunakan `@login_required`
- Menggunakan django-axes
- Menggunakan generic authentication error message

---

## Code Snippet

### TC-BA-01: Password Hashing Verification (White-box)

#### Register

##### Snippet before

```python
User.objects.create(
    username=username,
    password=request.POST.get('password')
)
```

##### Snippet after

```python
form = CustomUserCreationForm(request.POST)

if form.is_valid():
    user = form.save()
```

---

### TC-BA-02: Brute Force / Rate Limiting

#### Login

##### Snippet before

```python
MIDDLEWARE = [
    # middleware standar django
]
```

##### Snippet after

```python
INSTALLED_APPS = [
    'axes',
]

AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',
    'django.contrib.auth.backends.ModelBackend',
]

MIDDLEWARE = [
    'axes.middleware.AxesMiddleware',
]

AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = 1
```

---

### TC-BA-03: Session Token Invalidation setelah Logout

#### Fitur Logout

##### Snippet before

```python
def logout_vulnerable(request):
    del request.session['user_id']
    return redirect('login')
```

##### Snippet after

```python
def logout_view(request):
    logout(request)
    return redirect('login')
```

---

### TC-BA-04: Akses Halaman Terproteksi Tanpa Login

#### Login

##### Snippet before

```python
def dashboard_view(request):
    return render(
        request,
        'accounts/dashboard.html',
        {'user': request.user}
    )
```

##### Snippet after

```python
@login_required(login_url='login')
def dashboard_view(request):
    return render(
        request,
        'accounts/dashboard.html',
        {'user': request.user}
    )
```

---

### TC-BA-05: Informasi Error yang Tidak Informatif

#### Login

##### Snippet before

```python
if user_exists:
    messages.error(
        request,
        'Password yang Anda masukkan salah.'
    )
else:
    messages.error(
        request,
        'Username tidak ditemukan.'
    )
```

##### Snippet after

```python
messages.error(
    request,
    'username atau password salah.'
)
```

---

# Cross-Site Request Forgery (CSRF)

Implementasi secure coding untuk memitigasi CWE-352 (CSRF) dengan melakukan validasi token untuk menolak akses token invalid seperti token kadaluarsa atau menolak perubahan oleh penyerang.

## Teknik Mitigasi

- Menggunakan Django CSRF middleware
- Menggunakan `{% csrf_token %}`
- Menggunakan Same-Origin Enforcement via CSRF Token

---

## Code Snippet

### TC-CSRF-01: CSRF Token Presence on Forms

#### Accounts

##### Snippet before

```html
<form method="post" action="/accounts/login/">
    <input type="text" name="username">
    <input type="password" name="password">
    <button type="submit">Masuk</button>
</form>
```

##### Snippet after

```html
<form method="post">
    {% csrf_token %}

    <div class="form-group"></div>

    <button type="submit" class="btn-primary">
        Masuk
    </button>
</form>
```

---

### TC-CSRF-02: Request dengan CSRF Token Invalid Ditolak

#### Accounts

##### Snippet before

```python
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def login_view(request):
    pass
```

##### Snippet after

```python
MIDDLEWARE = [
    'django.middleware.csrf.CsrfViewMiddleware',
]
```

---

### TC-CSRF-03: Simulasi Cross-Origin Request (Tanpa Token)

#### Accounts

##### Snippet before

```html
<form action="http://localhost:8000/accounts/logout/" method="POST">
    <input type="submit" value="Klik untuk Menang Hadiah!">
</form>
```

##### Snippet after

```text
Snippet untuk mitigasi ini sama dengan TC-CSRF-02,
yaitu menggunakan CsrfViewMiddleware bawaan Django
yang diatur pada settings.py.
```

---

### TC-CSRF-04g: Form Pemesanan Ojek

##### Snippet before

```html
<form method="POST" action="/order/buat">
    <input type="text" name="titik_jemput">
    <button type="submit">Pesan</button>
</form>
```

##### Snippet after

```html
<form method="POST" action="{% url 'penumpang-pesanan' %}">
    {% csrf_token %}

    <input
        type="text"
        name="titik_jemput"
        required
    >

    <input
        type="text"
        name="titik_tujuan"
        required
    >

    <button type="submit">
        Konfirmasi Pesanan
    </button>
</form>
```

---

# Screenshot TC, Fitur Keamanan, dan Interface Fitur

https://drive.google.com/drive/folders/1cnOm08Dr_m-NgDKsB2SwwdjO4-jMYZtd

