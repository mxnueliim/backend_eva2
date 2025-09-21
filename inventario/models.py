from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db import transaction

class Categoria(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre

class Proveedor(models.Model):
    razon_social = models.CharField(max_length=180)
    rut = models.CharField(max_length=20)
    email = models.EmailField()
    telefono = models.CharField(max_length=30)

    def __str__(self):
        return f"{self.razon_social} ({self.rut})"

class Bodega(models.Model):
    nombre = models.CharField(max_length=120)
    ubicacion = models.CharField(max_length=180)

    def __str__(self):
        return self.nombre

class Producto(models.Model):
    sku = models.CharField(max_length=64, unique=True)  # SKU único
    nombre = models.CharField(max_length=180)
    categoria = models.ForeignKey('Categoria', on_delete=models.PROTECT, related_name='productos')
    proveedor = models.ForeignKey('Proveedor', on_delete=models.PROTECT, related_name='productos')
    precio = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    stock_actual = models.PositiveIntegerField(default=0)  # no negativo

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['sku'], name='uniq_producto_sku'),
            models.CheckConstraint(check=models.Q(stock_actual__gte=0), name='ck_stock_no_negativo'),
        ]

    def __str__(self):
        return f"{self.nombre} [{self.sku}]"

class Movimiento(models.Model):
    ENTRADA = 'ENTRADA'
    SALIDA = 'SALIDA'
    MERMA = 'MERMA'
    TIPO_CHOICES = [
        (ENTRADA, 'Entrada'),
        (SALIDA, 'Salida'),
        (MERMA, 'Merma'),
    ]

    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='movimientos')
    bodega   = models.ForeignKey(Bodega,   on_delete=models.PROTECT, related_name='movimientos')
    tipo     = models.CharField(max_length=10, choices=TIPO_CHOICES)
    cantidad = models.PositiveIntegerField()
    fecha    = models.DateTimeField(default=timezone.now)
    observacion = models.TextField(blank=True)

    class Meta:
        ordering = ['-fecha', '-id']

    # --- LÓGICA DE STOCK ---

    def _delta(self, tipo=None, cantidad=None) -> int:
        """ENTRADA suma; SALIDA/MERMA restan."""
        t = tipo if tipo is not None else self.tipo
        c = cantidad if cantidad is not None else self.cantidad
        return c if t == self.ENTRADA else -c

    def clean(self):
        """
        Valida que el stock NO quede negativo considerando:
        - creación: stock + delta
        - edición:  stock - old_delta + new_delta
        """
        prod = self.producto
        if self.pk:
            # edición: traer valores anteriores
            old = type(self).objects.get(pk=self.pk)
            old_delta = old._delta()
            new_delta = self._delta()
            proyectado = prod.stock_actual - old_delta + new_delta
        else:
            # creación
            proyectado = prod.stock_actual + self._delta()

        if proyectado < 0:
            raise ValidationError("El stock no puede quedar negativo.")

    @transaction.atomic
    def save(self, *args, **kwargs):
        """
        Aplica el ajuste de stock de forma atómica.
        - en creación: stock += delta
        - en edición:  stock = stock - old_delta + new_delta
        """
        self.full_clean()  # ejecuta clean()

        prod = self.producto
        if self.pk:
            old = type(self).objects.select_for_update().get(pk=self.pk)
            old_delta = old._delta()
            new_delta = self._delta()
            prod.stock_actual = prod.stock_actual - old_delta + new_delta
        else:
            new_delta = self._delta()
            prod = Producto.objects.select_for_update().get(pk=prod.pk)
            prod.stock_actual = prod.stock_actual + new_delta

        if prod.stock_actual < 0:
            raise ValidationError("El stock no puede quedar negativo.")

        prod.save(update_fields=['stock_actual'])
        super().save(*args, **kwargs)

    @transaction.atomic
    def delete(self, *args, **kwargs):
        """
        Eliminar el movimiento revierte su efecto:
        - borrar ENTRADA => stock disminuye
        - borrar SALIDA/MERMA => stock aumenta
        """
        prod = Producto.objects.select_for_update().get(pk=self.producto_id)
        reverse = -self._delta()  # revierte el signo
        nuevo = prod.stock_actual + reverse
        if nuevo < 0:
            raise ValidationError("Eliminar este movimiento dejaría stock negativo.")
        prod.stock_actual = nuevo
        prod.save(update_fields=['stock_actual'])
        return super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.tipo} x{self.cantidad} de {self.producto} ({self.fecha:%Y-%m-%d %H:%M})"