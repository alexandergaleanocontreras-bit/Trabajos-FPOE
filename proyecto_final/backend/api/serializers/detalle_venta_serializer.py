from rest_framework import serializers
from api.models import DetalleVenta


class DetalleVentaSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.ReadOnlyField(source='producto.nombre')
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = DetalleVenta
        fields = ['id', 'venta', 'producto', 'producto_nombre', 'cantidad', 'precio_unitario', 'subtotal']
        read_only_fields = ['precio_unitario']

    def get_subtotal(self, obj):
        return obj.cantidad * obj.precio_unitario

    def validate(self, datos):
        producto = datos.get('producto')
        cantidad = datos.get('cantidad')

        if cantidad is not None and cantidad <= 0:
            raise serializers.ValidationError({'cantidad': 'La cantidad debe ser mayor que cero.'})

        if producto and not producto.activo:
            raise serializers.ValidationError({'producto': 'No se puede vender un producto inactivo.'})

        if producto and cantidad and cantidad > producto.stock:
            raise serializers.ValidationError({
                'cantidad': f'Stock insuficiente. Solo quedan {producto.stock} unidades.'
            })

        return datos

    def create(self, validated_data):
        producto = validated_data['producto']
        cantidad = validated_data['cantidad']

        validated_data['precio_unitario'] = producto.precio
        producto.stock -= cantidad
        producto.save()

        return super().create(validated_data)
