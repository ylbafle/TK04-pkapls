from rest_framework import serializers
from ..models import Pesanan

class DriverUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pesanan
        fields = ['status']

    def validate_status(self, value):
        # Keamanan: Driver hanya boleh mengubah status ke 'diambil' atau 'selesai'
        choices = ['diambil', 'selesai', 'batal']
        if value not in choices:
            raise serializers.ValidationError("Status tidak valid untuk pengemudi.")
        return value