# inventario/api_urls.py
from django.urls import path, include
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .api_views import (
    CategoriaViewSet, ProveedorViewSet, BodegaViewSet,
    ProductoViewSet, MovimientoViewSet
)

router = DefaultRouter()
router.register('categorias',  CategoriaViewSet, basename='categoria')
router.register('proveedores', ProveedorViewSet, basename='proveedor')
router.register('bodegas',     BodegaViewSet,   basename='bodega')
router.register('productos',   ProductoViewSet, basename='producto')
router.register('movimientos', MovimientoViewSet, basename='movimiento')

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ping(request):
    return Response({"message": "pong", "user": request.user.username})

urlpatterns = [
    # Auth JWT
    path('auth/token/',   TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(),    name='token_refresh'),

    # Ping protegido
    path('ping/', ping, name='api_ping'),

    # Endpoints REST del router
    path('', include(router.urls)),
]
