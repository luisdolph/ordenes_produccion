from django.core.management.base import BaseCommand

from produccion.models import OrdenProduccion
from produccion.services import registrar_avance


class Command(BaseCommand):
    help = 'Carga órdenes de producción y avances de ejemplo (pendiente, en proceso y completada).'

    def handle(self, *args, **options):
        datos = [
            {
                'folio': 'OP-2026-001',
                'nombre_producto': 'Carcasa Metálica Modelo A',
                'cantidad_planeada': 100,
                'avances': [30, 70],  # Queda completada (100/100)
            },
            {
                'folio': 'OP-2026-002',
                'nombre_producto': 'Eje de Transmisión 12mm',
                'cantidad_planeada': 150,
                'avances': [40, 25],  # Queda en proceso (65/150)
            },
            {
                'folio': 'OP-2026-003',
                'nombre_producto': 'Soporte Industrial Reforzado',
                'cantidad_planeada': 80,
                'avances': [],  # Queda pendiente (0/80)
            },
            {
                'folio': 'OP-2026-004',
                'nombre_producto': 'Valvula Hidráulica Serie B',
                'cantidad_planeada': 200,
                'avances': [120],  # Queda en proceso (120/200)
            },
        ]

        creadas = 0
        for item in datos:
            orden, creada = OrdenProduccion.objects.get_or_create(
                folio=item['folio'],
                defaults={
                    'nombre_producto': item['nombre_producto'],
                    'cantidad_planeada': item['cantidad_planeada'],
                },
            )
            if creada:
                creadas += 1
                for cantidad in item['avances']:
                    registrar_avance(orden_id=orden.id, cantidad=cantidad)

        self.stdout.write(
            self.style.SUCCESS(f'Listo: se crearon {creadas} órdenes de prueba nuevas.')
        )