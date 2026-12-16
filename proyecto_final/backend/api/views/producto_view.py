from django.db.models import ProtectedError
from rest_framework import viewsets, status
from rest_framework.response import Response
from api.models import Producto
from api.serializers import ProductoSerializer


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.all().order_by('id')
    serializer_class = ProductoSerializer

    def destroy(self, request, *args, **kwargs):
        instancia = self.get_object()
        try:
            self.perform_destroy(instancia)
        except ProtectedError:
            return Response(
                {'detail': 'No se puede eliminar este producto porque ya tiene ventas registradas.'},
                status=status.HTTP_409_CONFLICT
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
