from django import forms
from .models import Producto, Movimiento, Categoria, Proveedor, Bodega

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ["sku", "nombre", "categoria", "proveedor", "precio"]
        # stock_actual lo manejamos por movimientos; no lo exponemos aquí
        widgets = {
            "sku": forms.TextInput(attrs={"class": "form-control"}),
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "categoria": forms.Select(attrs={"class": "form-select"}),
            "proveedor": forms.Select(attrs={"class": "form-select"}),
            "precio": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
        }

class MovimientoForm(forms.ModelForm):
    class Meta:
        model = Movimiento
        fields = ["producto", "bodega", "tipo", "cantidad", "fecha", "observacion"]
        widgets = {
            "producto": forms.Select(attrs={"class": "form-select"}),
            "bodega": forms.Select(attrs={"class": "form-select"}),
            "tipo": forms.Select(attrs={"class": "form-select"}),
            "cantidad": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "fecha": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
            "observacion": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ["nombre", "descripcion"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "descripcion": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
        }

class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = ["razon_social", "rut", "email", "telefono"]
        widgets = {
            "razon_social": forms.TextInput(attrs={"class": "form-control"}),
            "rut": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "telefono": forms.TextInput(attrs={"class": "form-control"}),
        }

class BodegaForm(forms.ModelForm):
    class Meta:
        model = Bodega
        fields = ["nombre", "ubicacion"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "ubicacion": forms.TextInput(attrs={"class": "form-control"}),
        }

