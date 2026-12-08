from rest_framework import serializers

from .models import AvanceProduccion, OrdenProduccion


class AvanceProduccionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AvanceProduccion
        fields = ['id', 'orden', 'cantidad', 'fecha_registro']
        read_only_fields = ['id', 'orden', 'fecha_registro']


class OrdenProduccionSerializer(serializers.ModelSerializer):
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    porcentaje_avance = serializers.FloatField(read_only=True)
    cantidad_restante = serializers.IntegerField(read_only=True)
    total_avances = serializers.SerializerMethodField()

    class Meta:
        model = OrdenProduccion
        fields = [
            'id',
            'folio',
            'nombre_producto',
            'cantidad_planeada',
            'cantidad_producida',
            'cantidad_restante',
            'porcentaje_avance',
            'estado',
            'estado_display',
            'fecha_creacion',
            'total_avances',
        ]
        read_only_fields = [
            'id',
            'cantidad_producida',
            'cantidad_restante',
            'porcentaje_avance',
            'estado',
            'estado_display',
            'fecha_creacion',
            'total_avances',
        ]
        extra_kwargs = {
            'folio': {
                'error_messages': {
                    'unique': 'Ya existe una orden de producción con este folio.',
                    'blank': 'El folio es obligatorio.',
                }
            },
            'nombre_producto': {
                'error_messages': {
                    'blank': 'El nombre del producto es obligatorio.',
                }
            },
            'cantidad_planeada': {
                'min_value': 1,
                'error_messages': {
                    'min_value': 'La cantidad planeada debe ser un entero mayor que cero.',
                    'invalid': 'Ingresa un número entero válido.',
                },
            },
        }

    def get_total_avances(self, obj) -> int:
        return obj.avances.count()

    def validate_folio(self, value: str) -> str:
        limpio = value.strip().upper()
        if not limpio:
            raise serializers.ValidationError('El folio no puede estar vacío.')
        return limpio

    def validate_nombre_producto(self, value: str) -> str:
        limpio = value.strip()
        if not limpio:
            raise serializers.ValidationError('El nombre del producto no puede estar vacío.')
        return limpio


class OrdenProduccionDetalleSerializer(OrdenProduccionSerializer):
    avances = AvanceProduccionSerializer(many=True, read_only=True)

    class Meta(OrdenProduccionSerializer.Meta):
        fields = OrdenProduccionSerializer.Meta.fields + ['avances']


class RegistrarAvanceInputSerializer(serializers.Serializer):
    cantidad = serializers.IntegerField(
        error_messages={
            'required': 'Debes indicar la cantidad de unidades fabricadas.',
            'invalid': 'La cantidad debe ser un número entero válido.',
            'null': 'La cantidad no puede ser nula.',
        }
    )