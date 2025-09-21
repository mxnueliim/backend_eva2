from django.contrib import admin
from .models import Categoria, Proveedor, Bodega, Producto, Movimiento

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)
    ordering = ("nombre",)

@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ("razon_social", "rut", "email", "telefono")
    search_fields = ("razon_social", "rut", "email")
    ordering = ("razon_social",)

@admin.register(Bodega)
class BodegaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "ubicacion")
    search_fields = ("nombre", "ubicacion")
    ordering = ("nombre",)

# ====== PERSONALIZADO (Producto) ——> cumple 2.1.2 punto 2 ======
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display  = ("sku", "nombre", "categoria", "proveedor", "precio", "stock_actual")
    search_fields = ("sku", "nombre")               # buscar por sku o nombre
    list_filter   = ("categoria", "proveedor")      # filtrar por categoría o proveedor
    ordering      = ("nombre",)
    list_per_page = 25
    readonly_fields = ("stock_actual",)             # evita modificar stock a mano

@admin.register(Movimiento)
class MovimientoAdmin(admin.ModelAdmin):
    list_display  = ("tipo", "producto", "bodega", "cantidad", "fecha", "observacion")
    search_fields = ("producto__sku", "producto__nombre", "bodega__nombre")
    list_filter   = ("tipo", "bodega", "fecha")
    date_hierarchy = "fecha"
    ordering     = ("-fecha", "-id")
    list_per_page = 25
