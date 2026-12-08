from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import OrdenProduccionViewSet

router = DefaultRouter()
router.register(r'ordenes', OrdenProduccionViewSet, basename='orden')

urlpatterns = [
    path('', include(router.urls)),
]