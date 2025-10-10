from rest_framework import viewsets, permissions
from .models import Categoria, Proveedor, Bodega, Producto, Movimiento
from .serializers import (
    CategoriaSerializer, ProveedorSerializer, BodegaSerializer,
    ProductoSerializer, MovimientoSerializer
)
from rest_framework.permissions import IsAuthenticated, SAFE_METHODS
from .permissions import IsConsultorReadOnly, DenyAll
from rest_framework.decorators import action
from rest_framework.response import Response

class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all().order_by('id')
    serializer_class = CategoriaSerializer
    permission_classes = [permissions.IsAuthenticated]

class ProveedorViewSet(viewsets.ModelViewSet):
    queryset = Proveedor.objects.all().order_by('id')
    serializer_class = ProveedorSerializer
    permission_classes = [permissions.IsAuthenticated]

class BodegaViewSet(viewsets.ModelViewSet):
    queryset = Bodega.objects.all().order_by('id')
    serializer_class = BodegaSerializer
    permission_classes = [permissions.IsAuthenticated]

class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.all().order_by('id')
    serializer_class = ProductoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        u = self.request.user
        if not u.is_authenticated:
            return [IsAuthenticated()]

        if u.is_superuser or u.groups.filter(name='Administrador').exists():
            return [IsAuthenticated()]  # full

        if u.groups.filter(name='Consultor').exists():
            return [IsConsultorReadOnly()]  # GET only

        if u.groups.filter(name='Vendedor').exists():
            if self.request.method in SAFE_METHODS:
                return [IsAuthenticated()]  # puede ver
            if self.request.method in ('POST', 'DELETE'):
                return [DenyAll()]         # no crear ni eliminar
            return [IsAuthenticated()]     # PATCH/PUT opcional (si no quieres, también DenyAll)

        return [IsAuthenticated()]
    
    @action(detail=False, methods=['get'])
    def bajo_stock(self, request):
        umbral = int(request.query_params.get('umbral', 5))
        qs = self.get_queryset().filter(stock_actual__lt=umbral)
        data = self.get_serializer(qs, many=True).data
        return Response(data)

class MovimientoViewSet(viewsets.ModelViewSet):
    queryset = Movimiento.objects.select_related('producto', 'bodega').all().order_by('id')
    serializer_class = MovimientoSerializer
    permission_classes = [permissions.IsAuthenticated]

    # Evitamos UPDATE para no descalzar stock
    http_method_names = ['get', 'post', 'delete', 'head', 'options']

    def perform_create(self, serializer):
        mov = serializer.save()
        p = mov.producto
        if mov.tipo == 'ENTRADA':
            p.stock_actual += mov.cantidad
        else:  # SALIDA
            p.stock_actual -= mov.cantidad
        p.save(update_fields=['stock_actual'])

    def perform_destroy(self, instance):
        # Revertimos el stock al borrar el movimiento
        p = instance.producto
        if instance.tipo == 'ENTRADA':
            p.stock_actual -= instance.cantidad
        else:  # SALIDA
            p.stock_actual += instance.cantidad
        p.save(update_fields=['stock_actual'])
        instance.delete()

    def get_permissions(self):
        u = self.request.user
        if not u.is_authenticated:
            return [IsAuthenticated()]

        if u.is_superuser or u.groups.filter(name='Administrador').exists():
            return [IsAuthenticated()]

        if u.groups.filter(name='Consultor').exists():
            return [IsConsultorReadOnly()]  # solo GET

        if u.groups.filter(name='Vendedor').exists():
            return [IsAuthenticated()]      # GET/POST/DELETE habilitados

        return [IsAuthenticated()]
