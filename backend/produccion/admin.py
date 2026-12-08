from django.contrib import admin

from .models import AvanceProduccion, OrdenProduccion


@admin.register(OrdenProduccion)
class OrdenProduccionAdmin(admin.ModelAdmin):
    list_display = ('folio', 'nombre_producto', 'cantidad_planeada', 'cantidad_producida', 'estado', 'fecha_creacion')
    list_filter = ('estado',)
    search_fields = ('folio', 'nombre_producto')


@admin.register(AvanceProduccion)
class AvanceProduccionAdmin(admin.ModelAdmin):
    list_display = ('orden', 'cantidad', 'fecha_registro')
    list_filter = ('fecha_registro',)
    search_fields = ('orden__folio',)