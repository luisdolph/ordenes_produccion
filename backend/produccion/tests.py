from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import AvanceProduccion, OrdenProduccion


class ProduccionAPITestCase(APITestCase):
    def setUp(self):
        self.url_ordenes = reverse('orden-list')
        self.orden = OrdenProduccion.objects.create(
            folio='OP-TEST-001',
            nombre_producto='Pieza Mecánica Estándar',
            cantidad_planeada=100,
        )
        self.url_avances = reverse('orden-avances', kwargs={'pk': self.orden.pk})

    def test_crear_orden_inicia_en_cero_y_pendiente(self):
        """Una orden nueva debe crearse con 0 producidas y estado pendiente."""
        payload = {
            'folio': 'op-test-002',
            'nombre_producto': 'Engranaje 24 dientes',
            'cantidad_planeada': 50,
        }
        response = self.client.post(self.url_ordenes, payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['folio'], 'OP-TEST-002')
        self.assertEqual(response.data['cantidad_producida'], 0)
        self.assertEqual(response.data['estado'], OrdenProduccion.Estado.PENDIENTE)
        self.assertEqual(response.data['porcentaje_avance'], 0.0)

    def test_avances_validos_actualizan_estado_y_completan_orden(self):
        """
        Escenario base del requerimiento: orden de 100 recibe avances de 30 y 70.
        Debe pasar de pendiente -> en_proceso -> completada y guardar el historial.
        """
        # Primer avance: 30 unidades -> en_proceso (30%)
        resp1 = self.client.post(self.url_avances, {'cantidad': 30}, format='json')
        self.assertEqual(resp1.status_code, status.HTTP_201_CREATED)

        self.orden.refresh_from_db()
        self.assertEqual(self.orden.cantidad_producida, 30)
        self.assertEqual(self.orden.estado, OrdenProduccion.Estado.EN_PROCESO)
        self.assertEqual(self.orden.porcentaje_avance, 30.0)

        # Segundo avance: 70 unidades -> completada (100%)
        resp2 = self.client.post(self.url_avances, {'cantidad': 70}, format='json')
        self.assertEqual(resp2.status_code, status.HTTP_201_CREATED)

        self.orden.refresh_from_db()
        self.assertEqual(self.orden.cantidad_producida, 100)
        self.assertEqual(self.orden.estado, OrdenProduccion.Estado.COMPLETADA)
        self.assertEqual(self.orden.porcentaje_avance, 100.0)
        self.assertEqual(AvanceProduccion.objects.filter(orden=self.orden).count(), 2)

    def test_rechaza_cantidades_invalidas_sin_alterar_datos(self):
        """Rechaza cero, negativos, decimales, texto y booleanos sin tocar orden ni historial."""
        valores_invalidos = [0, -15, 10.5, 'veinte', True, None]

        for valor in valores_invalidos:
            with self.subTest(cantidad=valor):
                resp = self.client.post(self.url_avances, {'cantidad': valor}, format='json')
                self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

        self.orden.refresh_from_db()
        self.assertEqual(self.orden.cantidad_producida, 0)
        self.assertEqual(self.orden.estado, OrdenProduccion.Estado.PENDIENTE)
        self.assertEqual(AvanceProduccion.objects.filter(orden=self.orden).count(), 0)

    def test_rechaza_exceso_de_produccion_sin_alterar_datos(self):
        """Impide que el acumulado supere la cantidad planeada y conserva intacto el historial."""
        # Registramos un avance válido de 60 (quedan 40 disponibles)
        self.client.post(self.url_avances, {'cantidad': 60}, format='json')

        # Intentamos registrar 41 (excedería 100)
        resp = self.client.post(self.url_avances, {'cantidad': 41}, format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('excede', resp.data['detail'].lower())

        self.orden.refresh_from_db()
        self.assertEqual(self.orden.cantidad_producida, 60)
        self.assertEqual(self.orden.estado, OrdenProduccion.Estado.EN_PROCESO)
        self.assertEqual(AvanceProduccion.objects.filter(orden=self.orden).count(), 1)

    def test_rechaza_avances_en_orden_completada(self):
        """Una vez completada la orden, cualquier avance posterior debe rechazarse."""
        self.client.post(self.url_avances, {'cantidad': 30}, format='json')
        self.client.post(self.url_avances, {'cantidad': 70}, format='json')

        resp = self.client.post(self.url_avances, {'cantidad': 1}, format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('completada', resp.data['detail'].lower())

        self.orden.refresh_from_db()
        self.assertEqual(self.orden.cantidad_producida, 100)
        self.assertEqual(self.orden.estado, OrdenProduccion.Estado.COMPLETADA)
        self.assertEqual(AvanceProduccion.objects.filter(orden=self.orden).count(), 2)

    def test_rechaza_folio_duplicado(self):
        """No permite crear dos órdenes con el mismo folio."""
        payload = {
            'folio': 'OP-TEST-001',
            'nombre_producto': 'Producto Duplicado',
            'cantidad_planeada': 20,
        }
        resp = self.client.post(self.url_ordenes, payload, format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)