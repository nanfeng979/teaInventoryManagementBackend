from django.shortcuts import render
from django.http import JsonResponse
from rest_framework import viewsets, filters, mixins
from .models import Tea, Order
from .serializers import TeaSerializer, OrderSerializer

# Create your views here.
def health_check(request):
    return JsonResponse({'status': 'ok', 'message': 'Tea Inventory Backend is running!'})

class TeaViewSet(viewsets.ModelViewSet):
    """
    API endpoint that converts Tea Inventory Management operations.
    Standard CRUD is handled by ModelViewSet.
    search query param is handled by SearchFilter.
    """
    queryset = Tea.objects.all()
    serializer_class = TeaSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'category']

class OrderViewSet(mixins.CreateModelMixin,
                   mixins.RetrieveModelMixin,
                   mixins.ListModelMixin,
                   viewsets.GenericViewSet):
    """
    API endpoint for Sales Orders.
    Supports Create (with inventory check), List and Retrieve.
    Update/Delete are disabled for data integrity in this simple version (restocking logic required).
    """
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    ordering_fields = ['created_at']


