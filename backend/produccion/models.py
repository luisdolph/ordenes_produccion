from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q


class OrdenProduccion(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = 'pendiente', 'Pendiente'
        EN_PROCESO = 'en_proceso', 'En proceso'
        COMPLETADA = 'completada', 'Completada'

    folio = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Folio',
    )
    nombre_producto = models.CharField(
        max_length=150,
        verbose_name='Nombre del producto',
    )
    cantidad_planeada = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Cantidad planeada',
    )
    cantidad_producida = models.PositiveIntegerField(
        default=0,
        verbose_name='Cantidad producida acumulada',
    )
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.PENDIENTE,
        verbose_name='Estado',
    )
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de creación',
    )

    class Meta:
        db_table = 'ordenes_produccion'
        ordering = ['-fecha_creacion', '-id']
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad_planeada__gt=0),
                name='chk_orden_cantidad_planeada_positiva',
            ),
            models.CheckConstraint(
                condition=Q(cantidad_producida__lte=F('cantidad_planeada')),
                name='chk_orden_producida_no_excede_planeada',
            ),
        ]

    @property
    def porcentaje_avance(self) -> float:
        if self.cantidad_planeada == 0:
            return 0.0
        return round((self.cantidad_producida / self.cantidad_planeada) * 100, 2)

    @property
    def cantidad_restante(self) -> int:
        return self.cantidad_planeada - self.cantidad_producida

    def __str__(self) -> str:
        return f'{self.folio} - {self.nombre_producto} ({self.estado})'


class AvanceProduccion(models.Model):
    orden = models.ForeignKey(
        OrdenProduccion,
        on_delete=models.CASCADE,
        related_name='avances',
        verbose_name='Orden de producción',
    )
    cantidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Unidades fabricadas',
    )
    fecha_registro = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha y hora de registro',
    )

    class Meta:
        db_table = 'avances_produccion'
        ordering = ['-fecha_registro', '-id']
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad__gt=0),
                name='chk_avance_cantidad_positiva',
            ),
        ]

    def __str__(self) -> str:
        return f'{self.orden.folio}: +{self.cantidad} uds ({self.fecha_registro:%Y-%m-%d %H:%M})'