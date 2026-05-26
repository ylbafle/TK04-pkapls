
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from accounts.models import CustomUser
from ride.models import Pesanan, Rating

@override_settings(
    AXES_ENABLED=False,
    AUTHENTICATION_BACKENDS=['django.contrib.auth.backends.ModelBackend']
)

class RideSecurityTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        # User Penumpang A
        self.penumpang_a = CustomUser.objects.create_user(
            username='penumpang_a', password='Password123', role='penumpang'
        )
        
        # User Penumpang B (Untuk test IDOR/BOLA)
        self.penumpang_b = CustomUser.objects.create_user(
            username='penumpang_b', password='Password123', role='penumpang'
        )
        
        # User Pengemudi
        self.pengemudi = CustomUser.objects.create_user(
            username='driver_1', password='Password123', role='pengemudi'
        )
        
        # Satu pesanan milik Penumpang A
        self.pesanan_a = Pesanan.objects.create(
            penumpang=self.penumpang_a,
            titik_jemput='Fasilkom UI',
            titik_tujuan='Stasiun PONDOK CINA',
            layanan='normalJek',
            status='menunggu'
        )

    # 1. BROKEN AUTH and ACCESS CONTROL
    def test_role_based_access_control(self):
        # Membuktikan bahwa Penumpang tidak bisa mengakses API milik Pengemudi.
        self.client.login(username='penumpang_a', password='Password123')
        
        response = self.client.get(reverse('pengemudi-pesanan'))
        
        # Ekspektasi: Ditolak (403 Forbidden) karena role-nya penumpang, bukan pengemudi
        self.assertEqual(response.status_code, 403)

    def test_idor_bola_prevention_on_cancel(self):
        # Membuktikan bahwa Penumpang B tidak bisa membatalkan pesanan milik Penumpang A.
        self.client.login(username='penumpang_b', password='Password123')
        
        # Penumpang B coba hit endpoint pembatalan untuk ID pesanan milik Penumpang A
        response = self.client.post(reverse('batal-pesanan', args=[self.pesanan_a.id]))        
        # Ekspektasi: 404 Not Found (Bukan 403, karena Django menyembunyikan eksistensi data dari user tak berhak)
        self.assertEqual(response.status_code, 404)
        
        # Pastikan status pesanan tidak berubah di database
        self.pesanan_a.refresh_from_db()
        self.assertEqual(self.pesanan_a.status, 'menunggu')

    # 2. CODE INJECTION PREVENTION (XSS)
    def test_xss_injection_on_riwayat(self):
        # Membuktikan bahwa input berbahaya pada detail pesanan disanitasi saat dirender di halaman riwayat.
        self.client.login(username='penumpang_a', password='Password123')
        
        # Buat pesanan dengan payload XSS berbahaya di titik tujuan
        malicious_payload = "<script>alert('Sistem Di-hack!')</script>"
        Pesanan.objects.create(
            penumpang=self.penumpang_a,
            titik_jemput='Margonda',
            titik_tujuan=malicious_payload,
            layanan='hematJek',
            status='selesai'
        )
        
        # Akses halaman riwayat
        response = self.client.get(reverse('riwayat'))

        # Ekspektasi: Halaman berhasil dimuat (200)
        self.assertEqual(response.status_code, 200)
        # Ekspektasi: Payload dirender dengan aman (HTML Entities Escape)
        self.assertContains(response, "&lt;script&gt;alert(&#x27;Sistem Di-hack!&#x27;)&lt;/script&gt;")
        # Ekspektasi: Script aslinya sudah tidak ada lagi di dalam HTML
        self.assertNotContains(response, malicious_payload)