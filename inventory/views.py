from django.shortcuts import render
from django.http import JsonResponse
from rest_framework import viewsets, filters, mixins
from rest_framework.pagination import PageNumberPagination
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status as drf_status
from django.db import transaction
from django.utils import timezone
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

    def get_queryset(self):
        qs = Order.objects.all()
        # By default, exclude voided orders from list results for GET /orders/
        if getattr(self, 'action', None) == 'list':
            include_void = self.request.query_params.get('include_void')
            if include_void is None or str(include_void).lower() not in ('1', 'true', 'yes'):
                qs = qs.exclude(status='voided')
        return qs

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


    @action(detail=True, methods=['post'], url_path='void')
    def void(self, request, pk=None):
        """Mark an order as voided and rollback the stock for its items in one transaction."""
        from django.db import transaction as _transaction
        order = self.get_object()

        if order.status == 'voided':
            return Response({"detail": "订单已作废"}, status=drf_status.HTTP_400_BAD_REQUEST)
        if order.status == 'deleted':
            return Response({"detail": "订单已删除，无法作废"}, status=drf_status.HTTP_400_BAD_REQUEST)

        reason = request.data.get('reason') or request.data.get('void_reason')
        performed_by = request.data.get('performed_by') or request.data.get('voided_by')

        with _transaction.atomic():
            # Rollback stock for each order item
            for item in order.items.select_related('tea').all():
                tea = item.tea
                tea.stock_quantity = (tea.stock_quantity or 0) + (item.quantity or 0)
                tea.save()

            # Mark order as voided
            order.status = 'voided'
            order.voided_at = timezone.now()
            order.void_reason = reason
            # store performed_by as integer if provided
            try:
                order.voided_by = int(performed_by) if performed_by is not None else None
            except Exception:
                order.voided_by = None
            order.save()

        return Response(OrderSerializer(order).data)


class CustomerViewSet(viewsets.ModelViewSet):
    """
    Customer management endpoints: list (array), create, partial_update, destroy
    """
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'phone']
    pagination_class = None  # Return array as in spec


