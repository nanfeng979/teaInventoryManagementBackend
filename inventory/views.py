from django.shortcuts import render
from django.http import JsonResponse
from rest_framework import viewsets, filters, mixins
from rest_framework.pagination import PageNumberPagination
from .models import Tea, Order, Customer
from .serializers import TeaSerializer, OrderSerializer, OrderUpdateSerializer, CustomerSerializer

# Create your views here.
def health_check(request):
    return JsonResponse({'status': 'ok', 'message': 'Tea Inventory Backend is running!'})

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 1000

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
    pagination_class = None # Explicitly disable pagination for Tea list as per spec

    def destroy(self, request, *args, **kwargs):
        from django.db.models.deletion import ProtectedError
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return JsonResponse({
                "detail": "该茶叶已被订单引用，无法删除。如需删除请先删除相关订单。"
            }, status=400)

class OrderViewSet(mixins.CreateModelMixin,
                   mixins.RetrieveModelMixin,
                   mixins.ListModelMixin,
                   mixins.UpdateModelMixin,
                   viewsets.GenericViewSet):
    """
    API endpoint for Sales Orders.
    Supports Create (with inventory check), List and Retrieve.
    Update is restricted to 'note' field via OrderUpdateSerializer.
    """
    queryset = Order.objects.all()
    ordering_fields = ['created_at']
    pagination_class = StandardResultsSetPagination

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return OrderUpdateSerializer
        return OrderSerializer

    def update(self, request, *args, **kwargs):
        from rest_framework.response import Response
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        return Response(OrderSerializer(instance).data)


class CustomerViewSet(viewsets.ModelViewSet):
    """
    Customer management endpoints: list (array), create, partial_update, destroy
    """
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'phone']
    pagination_class = None  # Return array as in spec


