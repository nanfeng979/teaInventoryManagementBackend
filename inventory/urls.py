from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TeaViewSet, OrderViewSet, CustomerViewSet, health_check

router = DefaultRouter()
router.register(r'teas', TeaViewSet)
router.register(r'orders', OrderViewSet)
router.register(r'customers', CustomerViewSet)

urlpatterns = [
    # Custom health check can be kept here or separately, but it's not resource based.
    # The routers provide urls like ^teas/$ and ^teas/{pk}/$
    path('', include(router.urls)),
]
