from rest_framework import serializers
from ..models import Pesanan, LAYANAN_TARIF

class PesananSerializer(serializers.ModelSerializer):
    # Kita buat 'penumpang' read_only agar tidak bisa dimanipulasi dari luar (CWE-285)
    penumpang = serializers.ReadOnlyField(source='penumpang.username')
    status = serializers.ReadOnlyField()
    layanan_nama = serializers.SerializerMethodField()
    layanan_tarif = serializers.SerializerMethodField()

    class Meta:
        model = Pesanan
        fields = ['id', 'penumpang', 'layanan', 'layanan_nama', 'layanan_tarif', 'titik_jemput', 'titik_tujuan', 'status', 'waktu_pesan']

    def get_layanan_nama(self, obj):
        """Get human-readable layanan name"""
        layanan_names = {
            'normalJek': 'NormalJek',
            'hematJek': 'HematJek',
            'premiumJek': 'PremiumJek',
        }
        return layanan_names.get(obj.layanan, obj.layanan)

    def get_layanan_tarif(self, obj):
        """Get tarif for the layanan"""
        return LAYANAN_TARIF.get(obj.layanan, 0)

    # Validasi tambahan untuk mencegah XSS (CWE-79)
    def validate_titik_jemput(self, value):
        from django.utils.html import escape
        return escape(value)