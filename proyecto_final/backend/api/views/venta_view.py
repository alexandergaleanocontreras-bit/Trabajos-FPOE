from rest_framework import viewsets
from api.models import Venta
from api.serializers import VentaSerializer


class VentaViewSet(viewsets.ModelViewSet):
    queryset = Venta.objects.all().order_by('-id')
    serializer_class = VentaSerializer

    def perform_destroy(self, instance):
        for detalle in instance.detalles.all():
            detalle.producto.stock += detalle.cantidad
            detalle.producto.save()
        instance.delete()
