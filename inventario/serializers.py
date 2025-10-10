from rest_framework import serializers
from .models import Categoria, Proveedor, Bodega, Producto, Movimiento

class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = '__all__'

class ProveedorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Proveedor
        fields = '__all__'

class BodegaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bodega
        fields = '__all__'

class ProductoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Producto
        fields = '__all__'

    # Reglas con tus campos reales
    def validate_sku(self, value):
        qs = Producto.objects.filter(sku=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("El SKU ya existe.")
        return value

    def validate(self, attrs):
        precio = attrs.get('precio', getattr(self.instance, 'precio', None))
        stock  = attrs.get('stock_actual', getattr(self.instance, 'stock_actual', None))
        if precio is not None and precio < 0:
            raise serializers.ValidationError({"precio": "No puede ser negativo."})
        if stock is not None and stock < 0:
            raise serializers.ValidationError({"stock_actual": "No puede ser negativo."})
        return attrs

class MovimientoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movimiento
        fields = '__all__'

    def validate(self, attrs):
        """
        Campos en tu tabla:
        - tipo: 'ENTRADA' | 'SALIDA' (según tus datos)
        - cantidad: int sin signo
        - producto: FK → usa 'stock_actual'
        """
        producto = attrs.get('producto') or getattr(self.instance, 'producto', None)
        tipo     = attrs.get('tipo')     or getattr(self.instance, 'tipo', None)
        cantidad = attrs.get('cantidad') or getattr(self.instance, 'cantidad', None)

        if not tipo or tipo not in ('ENTRADA', 'SALIDA'):
            raise serializers.ValidationError({"tipo": "Debe ser ENTRADA o SALIDA."})

        if cantidad is None or cantidad <= 0:
            raise serializers.ValidationError({"cantidad": "Debe ser > 0."})

        if producto and tipo == 'SALIDA':
            if producto.stock_actual - cantidad < 0:
                raise serializers.ValidationError(
                    {"cantidad": "El movimiento dejaría el stock_actual en negativo."}
                )
        return attrs