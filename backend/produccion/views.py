from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import OrdenProduccion
from .serializers import (
    AvanceProduccionSerializer,
    OrdenProduccionDetalleSerializer,
    OrdenProduccionSerializer,
    RegistrarAvanceInputSerializer,
)
from .services import ReglaNegocioError, registrar_avance


class OrdenProduccionViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """
    Endpoints disponibles:
    - GET    /api/ordenes/              -> Lista todas las órdenes (soporta ?estado=pendiente)
    - POST   /api/ordenes/              -> Crea una nueva orden
    - GET    /api/ordenes/{id}/         -> Detalle de una orden con su historial de avances
    - GET    /api/ordenes/{id}/avances/ -> Historial de avances de la orden
    - POST   /api/ordenes/{id}/avances/ -> Registra un nuevo avance aplicando reglas de negocio
    """

    queryset = OrdenProduccion.objects.prefetch_related('avances').all()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return OrdenProduccionDetalleSerializer
        return OrdenProduccionSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        estado = self.request.query_params.get('estado')
        if estado:
            queryset = queryset.filter(estado=estado)
        return queryset

    @action(detail=True, methods=['get', 'post'], url_path='avances')
    def avances(self, request, pk=None):
        orden = self.get_object()

        if request.method == 'GET':
            serializer = AvanceProduccionSerializer(orden.avances.all(), many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        # Rechazar explícitamente booleanos en JSON (en Python True/False son subclases de int)
        if isinstance(request.data.get('cantidad'), bool):
            return Response(
                {'detail': 'La cantidad del avance debe ser un número entero mayor que cero.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        input_serializer = RegistrarAvanceInputSerializer(data=request.data)
        if not input_serializer.is_valid():
            errores = input_serializer.errors.get('cantidad', ['Datos inválidos.'])
            return Response(
                {'detail': errores[0]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            orden_actualizada, avance_creado = registrar_avance(
                orden_id=orden.id,
                cantidad=input_serializer.validated_data['cantidad'],
            )
        except ReglaNegocioError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {
                'mensaje': 'Avance registrado correctamente.',
                'avance': AvanceProduccionSerializer(avance_creado).data,
                'orden': OrdenProduccionDetalleSerializer(orden_actualizada).data,
            },
            status=status.HTTP_201_CREATED,
        )