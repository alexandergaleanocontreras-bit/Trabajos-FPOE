from rest_framework import serializers
from api.models import Venta


class VentaSerializer(serializers.ModelSerializer):
    total = serializers.SerializerMethodField()

    class Meta:
        model = Venta
        fields = ['id', 'fecha', 'cliente', 'metodo_pago', 'observaciones', 'total']
        read_only_fields = ['fecha']

    def get_total(self, obj):
        return sum(d.cantidad * d.precio_unitario for d in obj.detalles.all())
