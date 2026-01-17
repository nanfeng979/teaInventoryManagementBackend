from django.shortcuts import render
from django.http import JsonResponse
from rest_framework import viewsets, filters
from .models import Tea
from .serializers import TeaSerializer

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


