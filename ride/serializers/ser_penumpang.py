from rest_framework import serializers
from ..models import Pesanan

class PesananSerializer(serializers.ModelSerializer):
    # Kita buat 'penumpang' read_only agar tidak bisa dimanipulasi dari luar (CWE-285)
    penumpang = serializers.ReadOnlyField(source='penumpang.username')
    status = serializers.ReadOnlyField()

    class Meta:
        model = Pesanan
        fields = ['id', 'penumpang', 'layanan', 'titik_jemput', 'titik_tujuan', 'status', 'waktu_pesan']

    # Validasi tambahan untuk mencegah XSS (CWE-79)
    def validate_titik_jemput(self, value):
        from django.utils.html import escape
        return escape(value)