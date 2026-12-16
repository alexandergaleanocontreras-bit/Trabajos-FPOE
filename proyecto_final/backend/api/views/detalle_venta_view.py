from rest_framework import viewsets
from api.models import DetalleVenta
from api.serializers import DetalleVentaSerializer


class DetalleVentaViewSet(viewsets.ModelViewSet):
    serializer_class = DetalleVentaSerializer

    def get_queryset(self):
        queryset = DetalleVenta.objects.all().order_by('id')
        venta_id = self.request.query_params.get('venta')
        if venta_id is not None:
            queryset = queryset.filter(venta_id=venta_id)
        return queryset

    def perform_destroy(self, instance):
        producto = instance.producto
        producto.stock += instance.cantidad
        producto.save()
        instance.delete()
