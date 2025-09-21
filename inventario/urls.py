from django.urls import path
from . import views

app_name = "inventario"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),

    # Productos
    path("productos/", views.ProductoListView.as_view(), name="producto_list"),
    path("productos/crear/", views.ProductoCreateView.as_view(), name="producto_create"),
    path("productos/<int:pk>/editar/", views.ProductoUpdateView.as_view(), name="producto_update"),
    path("productos/<int:pk>/eliminar/", views.ProductoDeleteView.as_view(), name="producto_delete"),
    path("productos/<int:pk>/", views.ProductoDetailView.as_view(), name="producto_detail"),

    # Movimientos
    path("movimientos/", views.MovimientoListView.as_view(), name="movimiento_list"),
    path("movimientos/crear/", views.MovimientoCreateView.as_view(), name="movimiento_create"),
    path("movimientos/<int:pk>/editar/", views.MovimientoUpdateView.as_view(), name="movimiento_update"),
    path("movimientos/<int:pk>/eliminar/", views.MovimientoDeleteView.as_view(), name="movimiento_delete"),

    # Categorías
    path("categorias/", views.CategoriaListView.as_view(), name="categoria_list"),
    path("categorias/crear/", views.CategoriaCreateView.as_view(), name="categoria_create"),
    path("categorias/<int:pk>/editar/", views.CategoriaUpdateView.as_view(), name="categoria_update"),
    path("categorias/<int:pk>/eliminar/", views.CategoriaDeleteView.as_view(), name="categoria_delete"),

    # Proveedores
    path("proveedores/", views.ProveedorListView.as_view(), name="proveedor_list"),
    path("proveedores/crear/", views.ProveedorCreateView.as_view(), name="proveedor_create"),
    path("proveedores/<int:pk>/editar/", views.ProveedorUpdateView.as_view(), name="proveedor_update"),
    path("proveedores/<int:pk>/eliminar/", views.ProveedorDeleteView.as_view(), name="proveedor_delete"),

    # Bodegas
    path("bodegas/", views.BodegaListView.as_view(), name="bodega_list"),
    path("bodegas/crear/", views.BodegaCreateView.as_view(), name="bodega_create"),
    path("bodegas/<int:pk>/editar/", views.BodegaUpdateView.as_view(), name="bodega_update"),
    path("bodegas/<int:pk>/eliminar/", views.BodegaDeleteView.as_view(), name="bodega_delete"),

]
