from django.contrib import messages
from django.db import IntegrityError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    ListView, CreateView, UpdateView, DeleteView, DetailView
)
from .models import Producto, Movimiento
from .forms import ProductoForm, MovimientoForm

from django.views.generic import TemplateView

        
from .models import Categoria, Proveedor, Bodega
from .forms import CategoriaForm, ProveedorForm, BodegaForm
from .mixins import FormMessagesMixin, DeleteMessagesMixin

class HomeView(TemplateView):
    template_name = "inventario/home.html"

# -------- Productos --------
class ProductoListView(ListView):
    model = Producto
    template_name = "inventario/producto_list.html"
    context_object_name = "productos"
    paginate_by = 20

class ProductoCreateView(FormMessagesMixin, CreateView):
    model = Producto
    form_class = ProductoForm
    template_name = "inventario/producto_form.html"
    success_url = reverse_lazy("inventario:producto_list")
    success_message = "Producto creado correctamente."

    def form_valid(self, form):
        try:
            messages.success(self.request, "Producto creado correctamente.")
            return super().form_valid(form)
        except IntegrityError:
            form.add_error("sku", "Este SKU ya existe.")
            return self.form_invalid(form)

class ProductoUpdateView(FormMessagesMixin, UpdateView):
    model = Producto
    form_class = ProductoForm
    template_name = "inventario/producto_form.html"
    success_url = reverse_lazy("inventario:producto_list")
    success_message = "Producto actualizado correctamente."


class ProductoDeleteView(DeleteMessagesMixin, DeleteView):
    model = Producto
    template_name = "inventario/confirm_delete.html"
    success_url = reverse_lazy("inventario:producto_list")
    delete_success_message = "Producto eliminado."

class ProductoDetailView(DetailView):
    """
    Muestra el producto y su histórico de movimientos (descendente).
    """
    model = Producto
    template_name = "inventario/producto_detail.html"
    context_object_name = "producto"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["movimientos"] = Movimiento.objects.filter(producto=self.object).order_by("-fecha", "-id")
        return ctx

# -------- Movimientos --------
class MovimientoListView(ListView):
    model = Movimiento
    template_name = "inventario/movimiento_list.html"
    context_object_name = "movimientos"
    paginate_by = 20

    def get_queryset(self):
        qs = super().get_queryset().select_related("producto", "bodega").order_by("-fecha", "-id")
        pid = self.request.GET.get("producto")
        if pid:
            qs = qs.filter(producto_id=pid)
        return qs

class MovimientoCreateView(FormMessagesMixin, CreateView):
    model = Movimiento
    form_class = MovimientoForm
    template_name = "inventario/movimiento_form.html"
    success_url = reverse_lazy("inventario:movimiento_list")
    success_message = "Movimiento registrado y stock actualizado."

    def form_valid(self, form):
        try:
            resp = super().form_valid(form)
            messages.success(self.request, "Movimiento registrado y stock actualizado.")
            return resp
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)

class MovimientoUpdateView(FormMessagesMixin, UpdateView):
    model = Movimiento
    form_class = MovimientoForm
    template_name = "inventario/movimiento_form.html"
    success_url = reverse_lazy("inventario:movimiento_list")
    success_message = "Movimiento actualizado y stock ajustado."

    def form_valid(self, form):
        try:
            resp = super().form_valid(form)
            messages.success(self.request, "Movimiento actualizado y stock ajustado.")
            return resp
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)

class MovimientoDeleteView(DeleteMessagesMixin, DeleteView):
    model = Movimiento
    template_name = "inventario/confirm_delete.html"
    success_url = reverse_lazy("inventario:movimiento_list")
    delete_success_message = "Movimiento eliminado y stock revertido."

    def delete(self, request, *args, **kwargs):
        try:
            messages.success(self.request, "Movimiento eliminado y stock revertido.")
            return super().delete(request, *args, **kwargs)
        except Exception as e:
            messages.error(self.request, f"No se pudo eliminar: {e}")
            return redirect(self.success_url)

# ----- CATEGORÍA -----
class CategoriaListView(ListView):
    model = Categoria
    template_name = "inventario/categoria_list.html"
    context_object_name = "categorias"
    paginate_by = 20

class CategoriaCreateView(FormMessagesMixin, CreateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = "inventario/categoria_form.html"
    success_url = reverse_lazy("inventario:categoria_list")
    success_message = "Categoría creada correctamente."

class CategoriaUpdateView(FormMessagesMixin, UpdateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = "inventario/categoria_form.html"
    success_url = reverse_lazy("inventario:categoria_list")
    success_message = "Categoría actualizada correctamente."

class CategoriaDeleteView(DeleteMessagesMixin, DeleteView):
    model = Categoria
    template_name = "inventario/confirm_delete.html"
    success_url = reverse_lazy("inventario:categoria_list")
    delete_success_message = "Categoría eliminada."

# ----- PROVEEDOR -----
class ProveedorListView(ListView):
    model = Proveedor
    template_name = "inventario/proveedor_list.html"
    context_object_name = "proveedores"
    paginate_by = 20

class ProveedorCreateView(FormMessagesMixin, CreateView):
    model = Proveedor
    form_class = ProveedorForm
    template_name = "inventario/proveedor_form.html"
    success_url = reverse_lazy("inventario:proveedor_list")
    success_message = "Proveedor creado correctamente."

class ProveedorUpdateView(FormMessagesMixin, UpdateView):
    model = Proveedor
    form_class = ProveedorForm
    template_name = "inventario/proveedor_form.html"
    success_url = reverse_lazy("inventario:proveedor_list")
    success_message = "Proveedor actualizado correctamente."

class ProveedorDeleteView(DeleteMessagesMixin, DeleteView):
    model = Proveedor
    template_name = "inventario/confirm_delete.html"
    success_url = reverse_lazy("inventario:proveedor_list")
    delete_success_message = "Proveedor eliminado."

# ----- BODEGA -----
class BodegaListView(ListView):
    model = Bodega
    template_name = "inventario/bodega_list.html"
    context_object_name = "bodegas"
    paginate_by = 20

class BodegaCreateView(FormMessagesMixin, CreateView):
    model = Bodega
    form_class = BodegaForm
    template_name = "inventario/bodega_form.html"
    success_url = reverse_lazy("inventario:bodega_list")
    success_message = "Bodega creada correctamente."

class BodegaUpdateView(FormMessagesMixin, UpdateView):
    model = Bodega
    form_class = BodegaForm
    template_name = "inventario/bodega_form.html"
    success_url = reverse_lazy("inventario:bodega_list")
    success_message = "Bodega actualizada correctamente."


class BodegaDeleteView(DeleteMessagesMixin, DeleteView):
    model = Bodega
    template_name = "inventario/confirm_delete.html"
    success_url = reverse_lazy("inventario:bodega_list")
    delete_success_message = "Bodega eliminada."

