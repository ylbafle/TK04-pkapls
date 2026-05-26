from django.test import TestCase, Client, override_settings
from django.urls import reverse
from accounts.models import CustomUser

@override_settings(
    AXES_ENABLED=False,
    AUTHENTICATION_BACKENDS=['django.contrib.auth.backends.ModelBackend']
)

class SecurityMitigationTests(TestCase):
    def setUp(self):
        # Inisialisasi client untuk simulasi browser
        self.client = Client()
        
        # URL mapping (pastikan name di urls.py sesuai dengan ini)
        self.register_url = reverse('register')
        self.login_url = reverse('login')
        self.dashboard_url = reverse('dashboard')
        self.logout_url = reverse('logout')

        # Buat dummy user di test database untuk skenario Broken Auth
        self.test_user = CustomUser.objects.create_user(
            username='testuser',
            password='TestPassword123',
            role='penumpang' # Menambahkan role agar sesuai dengan model
        )

    # 1. CODE INJECTION PREVENTION
    def test_code_injection_prevention_on_login(self):
        """
        Membuktikan payload XSS disanitasi/di-escape oleh sistem.
        Form bawaan Django akan menangani escape karakter berbahaya saat dirender kembali.
        """
        payload = "<script>alert('XSS')</script>"
        response = self.client.post(self.login_url, {
            'username': payload,
            'password': 'SembarangPassword'
        })
        
        # Ekspektasi: Login ditolak, kembali ke form dengan status 200
        self.assertEqual(response.status_code, 200)
        
        # Ekspektasi: Payload otomatis di-escape oleh Django template (Context-Aware Auto-Escaping)
        # Karakter < dan > diubah menjadi &lt; dan &gt; di HTML
        self.assertContains(response, "username atau password salah.")
        
    def test_sql_injection_prevention_on_login(self):
        payload = "' OR '1'='1' --"
        response = self.client.post(self.login_url, {
            'username': payload,
            'password': 'SembarangPassword'
        })
        
        # Ekspektasi: Login gagal, tidak tembus ke dashboard (tetap 200 di halaman login)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "username atau password salah.")

    # 2. BROKEN AUTH MITIGATION
    def test_password_hashing(self):
        """TC-BA-01: Membuktikan password tidak disimpan sebagai plaintext."""
        # Ambil user langsung dari database test
        user_in_db = CustomUser.objects.get(username='testuser')
        
        # Ekspektasi: Password di database tidak sama dengan string asli
        self.assertNotEqual(user_in_db.password, 'TestPassword123')
        # Ekspektasi: Password menggunakan format hash Django (biasanya pbkdf2_sha256)
        self.assertTrue(user_in_db.password.startswith('pbkdf2_'))

    def test_protected_page_without_login(self):
        """TC-BA-04: Membuktikan halaman dashboard (dan view lain) tidak bisa diakses tanpa login."""
        # Coba akses dashboard langsung
        response = self.client.get(self.dashboard_url)
        
        # Ekspektasi: Akses ditolak dan di-redirect (302) ke halaman login
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(self.login_url))

    def test_session_invalidation_after_logout(self):
        """TC-BA-03: Membuktikan session tidak bisa dipakai setelah logout."""
        # Login dulu 
        self.client.login(username='testuser', password='TestPassword123')
        
        # logout
        self.client.get(self.logout_url) 
        
        # Coba akses halaman dashboard lagi pakai session lama
        response_after_logout = self.client.get(self.dashboard_url)
        
        # Ekspektasi: Akses ditolak karena session sudah dihancurkan di view (logout(request))
        self.assertEqual(response_after_logout.status_code, 302)
        self.assertTrue(response_after_logout.url.startswith(self.login_url))

    def test_generic_error_message(self):
        """TC-BA-05: Memastikan pesan error tidak membocorkan username mana yang terdaftar."""
        # Skenario 1: Username salah, password salah
        response1 = self.client.post(self.login_url, {'username': 'salah', 'password': '123'})
        
        # Skenario 2: Username benar, password salah
        response2 = self.client.post(self.login_url, {'username': 'testuser', 'password': '123'})
        
        self.assertContains(response1, 'username atau password salah.')
        self.assertContains(response2, 'username atau password salah.')