from django.urls import path, include
from rest_framework.routers import DefaultRouter
from api.views import ProductoViewSet, VentaViewSet, DetalleVentaViewSet

router = DefaultRouter()
router.register('productos', ProductoViewSet, basename='producto')
router.register('ventas', VentaViewSet, basename='venta')
router.register('detalles', DetalleVentaViewSet, basename='detalle')

urlpatterns = [
    path('', include(router.urls)),
]
