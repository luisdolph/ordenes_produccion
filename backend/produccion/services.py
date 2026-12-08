from django.db import transaction

from .models import AvanceProduccion, OrdenProduccion


class ReglaNegocioError(Exception):
    """Error disparado cuando una operación viola una regla de negocio."""


def registrar_avance(*, orden_id: int, cantidad: int) -> tuple[OrdenProduccion, AvanceProduccion]:
    """
    Registra un avance de producción de forma atómica y segura ante concurrencia.
    Si cualquier regla falla, la transacción no modifica la orden ni su historial.
    """
    if isinstance(cantidad, bool) or not isinstance(cantidad, int) or cantidad <= 0:
        raise ReglaNegocioError('La cantidad del avance debe ser un número entero mayor que cero.')

    with transaction.atomic():
        orden = OrdenProduccion.objects.select_for_update().get(pk=orden_id)

        if orden.estado == OrdenProduccion.Estado.COMPLETADA:
            raise ReglaNegocioError(
                'No se pueden registrar nuevos avances en una orden completada.'
            )

        nueva_cantidad = orden.cantidad_producida + cantidad
        if nueva_cantidad > orden.cantidad_planeada:
            restante = orden.cantidad_planeada - orden.cantidad_producida
            raise ReglaNegocioError(
                f'El avance excede la cantidad planeada ({orden.cantidad_planeada}). '
                f'Cantidad máxima permitida: {restante} unidades.'
            )

        avance = AvanceProduccion.objects.create(
            orden=orden,
            cantidad=cantidad,
        )

        orden.cantidad_producida = nueva_cantidad
        if nueva_cantidad == orden.cantidad_planeada:
            orden.estado = OrdenProduccion.Estado.COMPLETADA
        else:
            orden.estado = OrdenProduccion.Estado.EN_PROCESO

        orden.save(update_fields=['cantidad_producida', 'estado'])

        return orden, avance